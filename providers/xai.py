import base64
import os
import requests
from .base import TTSProvider, Voice


_VOICES = [
    Voice("ara", "Ara", gender="female", notes="Warm, friendly; multilingual"),
    Voice("eve", "Eve", gender="female", notes="Energetic, upbeat; multilingual; default"),
    Voice("leo", "Leo", gender="male",   notes="Authoritative, strong; multilingual"),
    Voice("rex", "Rex", gender="male",   notes="Confident, clear; multilingual"),
    Voice("sal", "Sal", gender="male",   notes="Smooth, balanced; multilingual"),
]

_DEFAULT_VOICES = ["ara", "eve", "rex"]
_TTS_URL = "https://api.x.ai/v1/tts"


class XaiTTS(TTSProvider):
    """xAI Grok TTS via /v1/tts."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["X_AI_API_KEY"]

    @property
    def name(self) -> str:
        return "xai"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(
        self,
        text: str,
        voice_id: str,
        *,
        instructions: str | None = None,  # xAI TTS does not support instructions
    ) -> tuple[bytes, str]:
        resp = requests.post(
            _TTS_URL,
            headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"},
            json={"text": text, "voice_id": voice_id, "language": "auto"},
            timeout=30,
        )
        resp.raise_for_status()

        if "audio" in resp.headers.get("Content-Type", ""):
            return resp.content, "mp3"

        data = resp.json()
        if "audio" in data:
            return base64.b64decode(data["audio"]), "mp3"

        raise ValueError(f"Unexpected response keys: {list(data.keys())}")
