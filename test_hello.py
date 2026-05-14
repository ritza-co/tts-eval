#!/usr/bin/env python3
"""
One-shot hello-world test: each provider says its own name.
Makes exactly one API call per provider. Results saved to test_hello/.
"""

import json
import time
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from providers import REGISTRY, get_provider  # noqa: E402

OUT_DIR = Path("test_hello")
OUT_DIR.mkdir(exist_ok=True)

results = []
passed = []
failed = []

print(f"\nHello-world test — {len(REGISTRY)} providers\n{'─'*50}")

for key, cls in REGISTRY.items():
    try:
        provider = get_provider(key)
    except Exception as e:
        print(f"  {key:<14} ✗  (init failed) {e}")
        failed.append({"provider": key, "stage": "init", "error": str(e)})
        continue

    voice = provider.default_voices[0]
    text = f"Hello world, I am {provider.name}"

    print(f"  {key:<14} [{voice.id}] generating...", end=" ", flush=True)
    t0 = time.monotonic()
    try:
        audio, ext = provider.generate(text, voice.id)
        latency_ms = int((time.monotonic() - t0) * 1000)

        filename = f"{key}.{ext}"
        (OUT_DIR / filename).write_bytes(audio)

        size_kb = len(audio) // 1024
        print(f"✓  {size_kb} KB  {latency_ms} ms")
        passed.append(key)
        results.append({
            "provider": key,
            "provider_name": provider.name,
            "voice": voice.id,
            "text": text,
            "file": filename,
            "size_bytes": len(audio),
            "latency_ms": latency_ms,
            "status": "ok",
        })

    except Exception as e:
        latency_ms = int((time.monotonic() - t0) * 1000)
        print(f"✗  {e}")
        failed.append({"provider": key, "stage": "generate", "error": str(e)})
        results.append({
            "provider": key,
            "voice": voice.id,
            "text": text,
            "status": "error",
            "error": str(e),
            "latency_ms": latency_ms,
        })

(OUT_DIR / "results.json").write_text(json.dumps(results, indent=2))

print(f"\n{'─'*50}")
print(f"  ✓ {len(passed)} passed: {', '.join(passed)}")
if failed:
    print(f"  ✗ {len(failed)} failed: {', '.join(r['provider'] for r in failed)}")
print(f"\n  Audio: {OUT_DIR.resolve()}/")
print(f"  Log:   {OUT_DIR / 'results.json'}")
