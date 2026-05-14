import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("aura-2-asteria-en", "Asteria", gender="female", notes="Warm, expressive"),
    Voice("aura-2-luna-en",    "Luna",    gender="female", notes="Soft, conversational"),
    Voice("aura-2-orion-en",   "Orion",   gender="male",   notes="Smooth, balanced"),
    Voice("aura-2-zeus-en",    "Zeus",    gender="male",   notes="Deep, authoritative"),
]

_DEFAULT_VOICES = ["aura-2-asteria-en", "aura-2-orion-en"]


class DeepgramTTS(TTSProvider):
    """Deepgram Aura 2."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["DEEPGRAM_API_KEY"]

    @property
    def name(self) -> str:
        return "deepgram/aura-2"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        resp = requests.post(
            "https://api.deepgram.com/v1/speak",
            params={"model": voice_id},
            headers={
                "Authorization": f"Token {self._api_key}",
                "Content-Type": "application/json",
            },
            json={"text": text},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content, "mp3"
