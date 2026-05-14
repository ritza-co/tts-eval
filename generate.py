#!/usr/bin/env python3
"""
Generate TTS samples from one or more providers.

Usage:
    python generate.py "Your text here"
    python generate.py "Your text here" --providers openai xai
    python generate.py --file texts/sample.txt --providers xai
    python generate.py "Speak this." --instructions "Use a calm, slow pace."
    python generate.py "..." --voices alloy nova ara --play
    python generate.py --list-providers
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from providers import REGISTRY, get_provider  # noqa: E402 — after load_dotenv


def play(path: Path) -> None:
    player = "afplay" if sys.platform == "darwin" else "mpg123"
    subprocess.run([player, str(path)], check=False)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate TTS samples from multiple providers.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("text", nargs="?", help="Text to synthesise")
    parser.add_argument("--text", "-t",  dest="text_opt", metavar="TEXT",  help="Text to synthesise")
    parser.add_argument("--file", "-f",  metavar="PATH",  help="Read text from file")
    parser.add_argument(
        "--providers", "-p", nargs="+", metavar="NAME",
        choices=sorted(REGISTRY), default=sorted(REGISTRY),
        help=f"Providers to use (default: all). Available: {sorted(REGISTRY)}",
    )
    parser.add_argument(
        "--voices", nargs="+", metavar="VOICE_ID",
        help="Voice IDs to include. Applied as a filter across all providers — "
             "unrecognised IDs for a given provider are silently skipped.",
    )
    parser.add_argument(
        "--instructions", "-i", metavar="TEXT",
        help="Style instructions passed to providers that support them (e.g. OpenAI gpt-4o-mini-tts).",
    )
    parser.add_argument(
        "--out-dir", "-o", type=Path, metavar="DIR",
        help="Output directory (default: samples/YYYYMMDD_HHMMSS/)",
    )
    parser.add_argument("--play", action="store_true", help="Play each file after generating")
    parser.add_argument(
        "--list-providers", action="store_true",
        help="Print all registered providers and their voices, then exit",
    )
    args = parser.parse_args()

    if args.list_providers:
        for key in sorted(REGISTRY):
            p = get_provider(key)
            print(f"\n{p.name}  (key: '{key}')")
            for v in p.voices:
                tag = " [default]" if v in p.default_voices else ""
                print(f"  {v.id:<16} {v.gender:<8} {v.notes}{tag}")
        return

    # ── Resolve text ───────────────────────────────────────────────────────────
    text = args.text or args.text_opt
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8").strip()
    if not text:
        parser.error("Provide text as a positional arg, --text, or --file.")

    # ── Output directory ───────────────────────────────────────────────────────
    out_dir = args.out_dir or Path("samples") / time.strftime("%Y%m%d_%H%M%S")
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f'\nText: "{text[:120]}{"..." if len(text) > 120 else ""}"')
    print(f"Output: {out_dir.resolve()}/\n")

    # ── Generate ───────────────────────────────────────────────────────────────
    manifest: dict = {
        "text": text,
        "instructions": args.instructions,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "samples": [],
    }
    errors: list[tuple[str, str, str]] = []

    voice_filter = set(args.voices) if args.voices else None

    for provider_key in args.providers:
        provider = get_provider(provider_key)
        print(f"{provider.name}")

        voices = provider.default_voices if voice_filter is None else [
            v for v in provider.voices if v.id in voice_filter
        ]
        if not voices:
            print(f"  (no matching voices for filter {sorted(voice_filter)})")
            continue

        for voice in voices:
            safe_provider = provider_key.replace("/", "-")
            filename = f"{safe_provider}_{voice.id}"
            print(f"  [{voice.id}] generating...", end=" ", flush=True)
            t0 = time.monotonic()
            try:
                audio, ext = provider.generate(
                    text, voice.id, instructions=args.instructions
                )
                latency_ms = int((time.monotonic() - t0) * 1000)
                out_path = out_dir / f"{filename}.{ext}"
                out_path.write_bytes(audio)
                size_kb = len(audio) // 1024
                print(f"✓  {size_kb} KB  {latency_ms} ms  → {out_path.name}")
                manifest["samples"].append({
                    "provider": provider_key,
                    "provider_name": provider.name,
                    "voice": voice.id,
                    "voice_name": voice.name,
                    "file": out_path.name,
                    "format": ext,
                    "size_bytes": len(audio),
                    "latency_ms": latency_ms,
                })
                if args.play:
                    play(out_path)
            except Exception as exc:
                latency_ms = int((time.monotonic() - t0) * 1000)
                print(f"✗  {exc}")
                errors.append((provider_key, voice.id, str(exc)))

        print()

    # ── Manifest ───────────────────────────────────────────────────────────────
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2))

    # ── Summary ────────────────────────────────────────────────────────────────
    n_ok = len(manifest["samples"])
    print(f"{'─'*50}")
    print(f"  {n_ok} samples saved  |  {len(errors)} errors")
    print(f"  Manifest: {manifest_path}")
    if errors:
        print("\n  Errors:")
        for provider_key, voice_id, msg in errors:
            print(f"    {provider_key} [{voice_id}]: {msg}")
    print(f"{'─'*50}")


if __name__ == "__main__":
    main()
