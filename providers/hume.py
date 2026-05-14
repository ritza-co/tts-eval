import base64
import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("Male English Actor",   "Male English Actor",   gender="male"),
    Voice("Female English Actor", "Female English Actor", gender="female"),
]

_DEFAULT_VOICES = ["Female English Actor", "Male English Actor"]


class HumeTTS(TTSProvider):
    """Hume AI Octave TTS v2 — contextual speech model."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["HUME_API_KEY"]

    @property
    def name(self) -> str:
        return "hume/octave-2"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        resp = requests.post(
            "https://api.hume.ai/v0/tts",
            headers={
                "X-Hume-Api-Key": self._api_key,
                "Content-Type": "application/json",
            },
            json={
                "utterances": [
                    {
                        "text": text,
                        "voice": {"name": voice_id, "provider": "HUME_AI"},
                    }
                ],
                "format": {"type": "mp3"},
                "version": "2",
            },
            timeout=30,
        )
        resp.raise_for_status()
        audio_b64 = resp.json()["generations"][0]["audio"]
        return base64.b64decode(audio_b64), "mp3"
