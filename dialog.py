"""
Dialog generation — calls a provider once per line and stitches clips into a
single WAV file with a short silence between each turn.
Uses ffmpeg directly so it works regardless of Python version.
"""

import io
import subprocess
import tempfile
import time
import wave
from pathlib import Path

from providers import get_provider

SILENCE_MS = 600
SAMPLE_RATE = 24000


def _silence_wav(ms: int) -> bytes:
    """Return a minimal WAV file containing silence of the given duration."""
    n_frames = int(SAMPLE_RATE * ms / 1000)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(b"\x00" * n_frames * 2)
    return buf.getvalue()


def _concat_with_ffmpeg(clip_files: list[Path], out_path: Path) -> None:
    """Use ffmpeg concat demuxer to join clips (handles mixed MP3/WAV) into WAV."""
    concat_list = out_path.parent / "_concat_list.txt"
    lines = []
    for p in clip_files:
        lines.append(f"file '{p.resolve()}'")
    concat_list.write_text("\n".join(lines))

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_list),
            "-ac", "1",
            "-ar", str(SAMPLE_RATE),
            "-sample_fmt", "s16",
            str(out_path),
        ],
        check=True,
        capture_output=True,
    )
    concat_list.unlink(missing_ok=True)


def generate_dialog(
    provider_key: str,
    lines: list[tuple[str, str]],
    voice_pair: tuple[str, str],
    out_path: Path,
) -> dict:
    """
    Generate a stitched dialog WAV for one provider.
    Returns a result dict with timing and status info.
    """
    provider = get_provider(provider_key)
    voice_a, voice_b = voice_pair
    silence = _silence_wav(SILENCE_MS)

    line_timings: list[dict] = []
    t_start = time.monotonic()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        clip_files: list[Path] = []

        # Write silence clip once
        silence_path = tmp / "silence.wav"
        silence_path.write_bytes(silence)

        for idx, (char, text) in enumerate(lines):
            voice_id = voice_a if char == "A" else voice_b
            t0 = time.monotonic()
            audio, ext = provider.generate(text, voice_id)
            latency_ms = int((time.monotonic() - t0) * 1000)

            clip_path = tmp / f"line_{idx:02d}.{ext}"
            clip_path.write_bytes(audio)

            if idx > 0:
                clip_files.append(silence_path)
            clip_files.append(clip_path)

            # Estimate duration from file size (rough, good enough for logging)
            line_timings.append({
                "char": char,
                "voice": voice_id,
                "latency_ms": latency_ms,
                "size_bytes": len(audio),
            })

        _concat_with_ffmpeg(clip_files, out_path)

    # Get final duration from output WAV
    with wave.open(str(out_path)) as wf:
        duration_ms = int(wf.getnframes() / wf.getframerate() * 1000)

    return {
        "provider": provider_key,
        "provider_name": provider.name,
        "file": out_path.name,
        "total_ms": int((time.monotonic() - t_start) * 1000),
        "dialog_duration_ms": duration_ms,
        "lines": line_timings,
        "status": "ok",
    }
