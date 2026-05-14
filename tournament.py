#!/usr/bin/env python3
"""
Blind TTS tournament runner.

Usage:
    python tournament.py --scenario the_news    generate
    python tournament.py --scenario hold_message generate
    python tournament.py --scenario hold_message test
    python tournament.py --scenario hold_message results
"""

import argparse
import importlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from dialog import generate_dialog
from providers import REGISTRY, get_provider


# ── Scenario loading ──────────────────────────────────────────────────────────

def load_scenario(name: str):
    try:
        return importlib.import_module(f"scenarios.{name}")
    except ModuleNotFoundError:
        print(f"Unknown scenario '{name}'. Add scenarios/{name}.py to define it.")
        sys.exit(1)


# ── Paths ─────────────────────────────────────────────────────────────────────

def paths(scenario_id: str):
    d = Path("tournament") / scenario_id
    return {
        "dir":     d,
        "audio":   d / "audio",
        "reveal":  d / "reveal.json",
        "bracket": d / "bracket.json",
        "results": d / "results.json",
    }


# ── Bracket helpers ───────────────────────────────────────────────────────────

def setup_bracket(providers: list[str], p: dict) -> tuple[dict, dict]:
    shuffled = list(providers)
    random.shuffle(shuffled)
    reveal = {f"P{i+1:02d}": prov for i, prov in enumerate(shuffled)}
    slots = list(reveal.keys())
    half = (len(slots) + 1) // 2  # group1 gets the extra slot if odd total
    group1, group2 = slots[:half], slots[half:]
    bracket = {
        "group1": {"slots": group1, "rounds": []},
        "group2": {"slots": group2, "rounds": []},
        "final": None,
        "champion": None,
    }
    p["dir"].mkdir(parents=True, exist_ok=True)
    p["bracket"].write_text(json.dumps(bracket, indent=2))
    p["reveal"].write_text(json.dumps(reveal, indent=2))
    return bracket, reveal


# ── Generation ────────────────────────────────────────────────────────────────

def generate_narration(provider_key: str, segments: list[str], voice_id: str, out_path: Path, instructions: str | None = None) -> dict:
    """Generate a multi-segment narration (single voice, stitched) and save as WAV."""
    import io, wave, subprocess as sp, tempfile
    from dialog import _silence_wav, _concat_with_ffmpeg
    SILENCE_MS = 250
    provider = get_provider(provider_key)
    t_start = time.monotonic()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        silence_path = tmp / "silence.wav"
        silence_path.write_bytes(_silence_wav(SILENCE_MS))
        clip_files: list[Path] = []

        for idx, text in enumerate(segments):
            t0 = time.monotonic()
            audio, ext = provider.generate(text, voice_id, instructions=instructions)
            clip_path = tmp / f"seg_{idx:02d}.{ext}"
            clip_path.write_bytes(audio)
            if idx > 0:
                clip_files.append(silence_path)
            clip_files.append(clip_path)

        _concat_with_ffmpeg(clip_files, out_path)

    with wave.open(str(out_path)) as wf:
        duration_ms = int(wf.getnframes() / wf.getframerate() * 1000)

    return {
        "provider": provider_key,
        "provider_name": provider.name,
        "voice": voice_id,
        "file": out_path.name,
        "duration_ms": duration_ms,
        "total_ms": int((time.monotonic() - t_start) * 1000),
        "status": "ok",
    }


def generate_single(provider_key: str, text: str, voice_id: str, out_path: Path) -> dict:
    """Generate a single-voice clip and save as WAV."""
    import io, wave, subprocess as sp, tempfile
    provider = get_provider(provider_key)
    t0 = time.monotonic()
    audio, ext = provider.generate(text, voice_id)
    latency_ms = int((time.monotonic() - t0) * 1000)

    if ext == "wav":
        out_path.write_bytes(audio)
    else:
        # Convert to WAV via ffmpeg
        with tempfile.NamedTemporaryFile(suffix=f".{ext}", delete=False) as tmp:
            tmp.write(audio)
            tmp_path = tmp.name
        sp.run(
            ["ffmpeg", "-y", "-i", tmp_path,
             "-ac", "1", "-ar", "24000", "-sample_fmt", "s16", str(out_path)],
            check=True, capture_output=True,
        )
        Path(tmp_path).unlink(missing_ok=True)

    with wave.open(str(out_path)) as wf:
        duration_ms = int(wf.getnframes() / wf.getframerate() * 1000)

    return {
        "provider": provider_key,
        "provider_name": provider.name,
        "voice": voice_id,
        "file": out_path.name,
        "duration_ms": duration_ms,
        "latency_ms": latency_ms,
        "status": "ok",
    }


# ── Commands ──────────────────────────────────────────────────────────────────

def cmd_generate(scenario, p: dict, args):
    p["audio"].mkdir(parents=True, exist_ok=True)

    if p["bracket"].exists() and p["reveal"].exists():
        bracket = json.loads(p["bracket"].read_text())
        reveal  = json.loads(p["reveal"].read_text())
        print("Using existing bracket.\n")
    else:
        available = [k for k in REGISTRY if _has_voice(scenario, k)]
        bracket, reveal = setup_bracket(available, p)
        print("New bracket created — don't peek at reveal.json!\n")

    results = json.loads(p["results"].read_text()) if p["results"].exists() else {}
    scenario_type = getattr(scenario, "SCENARIO_TYPE", "dialog")

    print(f"Scenario: {scenario.SCENARIO_LABEL}")
    print(f"Generating {len(reveal)} clips...\n")

    errors = []
    for slot, provider_key in reveal.items():
        out_path = p["audio"] / f"{slot}.wav"
        if out_path.exists() and not args.force:
            print(f"  {slot}  skipped (exists)")
            continue

        print(f"  {slot}  generating...", end=" ", flush=True)
        try:
            if scenario_type == "dialog":
                voice_pair = scenario.VOICE_PAIRS[provider_key]
                result = generate_dialog(provider_key, scenario.LINES, voice_pair, out_path)
                dur = result["dialog_duration_ms"] / 1000
            elif scenario_type == "annotated_dialog":
                voice_pair = scenario.VOICE_PAIRS[provider_key]
                lines = scenario.SCRIPTS[provider_key]
                result = generate_dialog(provider_key, lines, voice_pair, out_path)
                dur = result["dialog_duration_ms"] / 1000
            elif scenario_type == "annotated_narration":
                voice_id = scenario.VOICES[provider_key]
                segments = scenario.SCRIPTS[provider_key]
                result = generate_narration(provider_key, segments, voice_id, out_path)
                dur = result["duration_ms"] / 1000
            elif scenario_type == "narration":
                voice_id = scenario.VOICES[provider_key]
                provider_instructions = getattr(scenario, "INSTRUCTIONS", {}).get(provider_key)
                result = generate_narration(provider_key, scenario.SEGMENTS, voice_id, out_path, instructions=provider_instructions)
                dur = result["duration_ms"] / 1000
            else:
                voice_id = scenario.VOICES[provider_key]
                result = generate_single(provider_key, scenario.TEXT, voice_id, out_path)
                dur = result["duration_ms"] / 1000
            ms = result.get("latency_ms", result.get("total_ms", 0))
            print(f"✓  {dur:.1f}s  ({ms}ms)")
            results[slot] = result
        except Exception as e:
            print(f"✗  {e}")
            errors.append({"slot": slot, "provider": provider_key, "error": str(e)})

    p["results"].write_text(json.dumps(results, indent=2))

    print(f"\n{'─'*50}")
    print(f"  {len(results)} clips ready  |  {len(errors)} errors")
    if errors:
        for e in errors:
            print(f"    {e['slot']} ({e['provider']}): {e['error']}")
    print(f"\nRun: python tournament.py --scenario {scenario.SCENARIO_ID} test")


def _has_voice(scenario, provider_key: str) -> bool:
    t = getattr(scenario, "SCENARIO_TYPE", "dialog")
    if t in ("dialog", "annotated_dialog"):
        return provider_key in scenario.VOICE_PAIRS
    return provider_key in scenario.VOICES  # narration + single both use VOICES


# ── Test runner ───────────────────────────────────────────────────────────────

def play(path: Path) -> None:
    subprocess.run(["afplay" if sys.platform == "darwin" else "mpg123", str(path)], check=False)


def cmd_test(scenario, p: dict, args):
    for f in (p["bracket"], p["results"]):
        if not f.exists():
            print(f"Missing {f}. Run generate first.")
            sys.exit(1)

    bracket = json.loads(p["bracket"].read_text())
    saved   = json.loads(p["results"].read_text())
    matches: dict = saved.get("_matches", {})

    print(f"\nBlind TTS Tournament — {scenario.SCENARIO_LABEL}")
    print("Controls: A  B  R (replay)  S (skip)  Q (quit)\n")

    def save():
        saved["_matches"] = matches
        p["results"].write_text(json.dumps(saved, indent=2))

    def run_group(group_key: str) -> str | None:
        current = list(bracket[group_key]["slots"])
        round_num = 0
        while len(current) > 1:
            round_num += 1
            next_round = []
            print(f"\n{'═'*55}")
            g = "1" if group_key == "group1" else "2"
            print(f"Group {g} — Round {round_num}")
            for i in range(0, len(current) - 1, 2):
                slot_a, slot_b = current[i], current[i + 1]
                mid = f"{group_key}_r{round_num}_{slot_a}v{slot_b}"
                if mid in matches:
                    w = matches[mid]["winner"]
                    print(f"\n  {slot_a} vs {slot_b}  →  already rated, winner: {w}")
                    next_round.append(w)
                    continue
                pa = p["audio"] / f"{slot_a}.wav"
                pb = p["audio"] / f"{slot_b}.wav"
                if not pa.exists() or not pb.exists():
                    print(f"\n  {slot_a} vs {slot_b}  — audio missing, skipping")
                    next_round.append(slot_a)
                    continue
                print(f"\n  {slot_a} vs {slot_b}")
                winner = None
                while winner is None:
                    input(f"    Enter to play {slot_a}... ")
                    play(pa)
                    input(f"    Enter to play {slot_b}... ")
                    play(pb)
                    raw = input("\n    Better? [A / B / R=replay / S=skip / Q=quit]: ").strip().upper()
                    if raw == "Q":
                        save()
                        print("\nProgress saved.")
                        return None
                    if raw == "R":
                        continue
                    if raw == "S":
                        winner = slot_a
                        break
                    if raw in ("A", "B"):
                        winner = slot_a if raw == "A" else slot_b
                        matches[mid] = {"slot_a": slot_a, "slot_b": slot_b, "winner": winner, "choice": raw}
                        save()
                next_round.append(winner)
            if len(current) % 2 == 1:
                bye = current[-1]
                print(f"\n  {bye}  — bye this round")
                next_round.append(bye)
            current = next_round
        return current[0] if current else None

    g1 = run_group("group1")
    if g1 is None:
        return
    g2 = run_group("group2")
    if g2 is None:
        return

    print(f"\n{'═'*55}")
    print("GRAND FINAL")
    print(f"\n  {g1}  vs  {g2}")

    fid = f"final_{g1}v{g2}"
    champion = None
    if fid in matches:
        champion = matches[fid]["winner"]
    else:
        while champion is None:
            input(f"\n    Enter to play {g1}... ")
            play(p["audio"] / f"{g1}.wav")
            input(f"    Enter to play {g2}... ")
            play(p["audio"] / f"{g2}.wav")
            raw = input("\n    Winner? [A / B / R=replay]: ").strip().upper()
            if raw == "R":
                continue
            if raw in ("A", "B"):
                champion = g1 if raw == "A" else g2
                matches[fid] = {"slot_a": g1, "slot_b": g2, "winner": champion, "choice": raw}
                save()

    bracket["champion"] = champion
    p["bracket"].write_text(json.dumps(bracket, indent=2))
    print(f"\n  Champion slot: {champion}")
    print(f"Run: python tournament.py --scenario {scenario.SCENARIO_ID} results")


def cmd_results(scenario, p: dict, args):
    for f in (p["bracket"], p["results"], p["reveal"]):
        if not f.exists():
            print(f"Missing {f}.")
            sys.exit(1)

    bracket = json.loads(p["bracket"].read_text())
    reveal  = json.loads(p["reveal"].read_text())
    saved   = json.loads(p["results"].read_text())
    matches = saved.get("_matches", {})

    print(f"\n{'═'*55}")
    print(f"RESULTS — {scenario.SCENARIO_LABEL}")
    print(f"{'═'*55}\n")

    for mid, r in matches.items():
        pa, pb, w = r["slot_a"], r["slot_b"], r["winner"]
        print(f"  {pa} ({reveal.get(pa,'?')})  vs  {pb} ({reveal.get(pb,'?')})  →  {w} ({reveal.get(w,'?')})")

    champion = bracket.get("champion")
    if champion:
        print(f"\n{'═'*55}")
        print(f"\n  Champion: {reveal.get(champion, '?')}  ({champion})")
        print(f"{'═'*55}")


# ── CLI ───────────────────────────────────────────────────────────────────────

def _pick_scenario() -> str:
    scenario_dir = Path("scenarios")
    options = sorted(
        f.stem for f in scenario_dir.glob("*.py")
        if not f.stem.startswith("_")
    )
    print("\nAvailable scenarios:")
    for i, name in enumerate(options, 1):
        mod = importlib.import_module(f"scenarios.{name}")
        label = getattr(mod, "SCENARIO_LABEL", name)
        print(f"  {i}. {label}  [{name}]")
    while True:
        raw = input("\nPick a scenario (number or name): ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        if raw in options:
            return raw
        print(f"  Invalid choice '{raw}', try again.")


def _pick_command() -> str:
    options = [("generate", "Generate audio clips"), ("test", "Run blind bracket"), ("results", "Reveal results")]
    print("\nWhat would you like to do?")
    for i, (cmd, desc) in enumerate(options, 1):
        print(f"  {i}. {desc}  [{cmd}]")
    while True:
        raw = input("\nPick an action (number or name): ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1][0]
        if raw in (c for c, _ in options):
            return raw
        print(f"  Invalid choice '{raw}', try again.")


def main():
    parser = argparse.ArgumentParser(description="Blind TTS tournament runner")
    parser.add_argument("--scenario", "-s", default=None, help="Scenario to run")
    subs = parser.add_subparsers(dest="cmd")

    gen = subs.add_parser("generate", help="Generate all clips")
    gen.add_argument("--force", action="store_true", help="Regenerate existing files")
    subs.add_parser("test",    help="Run the blind bracket")
    subs.add_parser("results", help="Reveal provider names and print standings")

    args = parser.parse_args()

    scenario_name = args.scenario or _pick_scenario()
    cmd           = args.cmd      or _pick_command()

    scen = load_scenario(scenario_name)
    p    = paths(scen.SCENARIO_ID)

    if not hasattr(args, "force"):
        args.force = False

    {"generate": cmd_generate, "test": cmd_test, "results": cmd_results}[cmd](scen, p, args)


if __name__ == "__main__":
    main()
