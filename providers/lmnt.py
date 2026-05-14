import os
import requests
from .base import TTSProvider, Voice

# LMNT voices are account-specific; these are stable preset voices available on all accounts
_VOICES = [
    Voice("leah",   "Leah",   gender="female", notes="Natural, warm"),
    Voice("zoe",    "Zoe",    gender="female", notes="Bright, clear"),
    Voice("daniel", "Daniel", gender="male",   notes="Smooth, professional"),
    Voice("ryan",   "Ryan",   gender="male",   notes="Warm, conversational"),
]

_DEFAULT_VOICES = ["leah", "daniel"]
_MODEL = "blizzard"


class LMNTTTS(TTSProvider):
    """LMNT Blizzard 1.4 — low latency, high quality."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["LMNT_API_KEY"]

    @property
    def name(self) -> str:
        return f"lmnt/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        resp = requests.post(
            "https://api.lmnt.com/v1/ai/speech/bytes",
            headers={
                "X-API-Key": self._api_key,
                "Content-Type": "application/json",
            },
            json={
                "text": text,
                "voice": voice_id,
                "model": _MODEL,
                "format": "mp3",
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content, "mp3"
