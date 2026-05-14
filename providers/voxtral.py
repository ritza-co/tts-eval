import base64
import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("en_paul_neutral",    "Paul",    gender="male",   language="en"),
    Voice("en_anna_neutral",    "Anna",    gender="female", language="en"),
    Voice("gb_jane_neutral",    "Jane",    gender="female", language="en", notes="British English"),
    Voice("gb_william_neutral", "William", gender="male",   language="en", notes="British English"),
]

_DEFAULT_VOICES = ["en_anna_neutral", "en_paul_neutral"]
_MODEL = "voxtral-mini-tts-2603"


class VoxtralTTS(TTSProvider):
    """Mistral Voxtral TTS."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["VOXTRAL_API_KEY"]

    @property
    def name(self) -> str:
        return f"mistral/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        resp = requests.post(
            "https://api.mistral.ai/v1/audio/speech",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": _MODEL,
                "input": text,
                "voice_id": voice_id,
                "response_format": "mp3",
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        return base64.b64decode(data["audio_data"]), "mp3"
