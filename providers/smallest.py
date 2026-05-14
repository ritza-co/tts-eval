import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("avery",    "Avery",    gender="female", notes="Young, conversational, American"),
    Voice("mia",      "Mia",      gender="female", notes="American"),
    Voice("quinn",    "Quinn",    gender="female", notes="American"),
    Voice("christine","Christine",gender="female", notes="American"),
    Voice("john",     "John",     gender="male",   notes="American"),
    Voice("ronald",   "Ronald",   gender="male",   notes="American"),
    Voice("liam",     "Liam",     gender="male",   notes="British"),
]

_DEFAULT_VOICES = ["avery", "john"]
_MODEL = "lightning-v3.1"


class SmallestTTS(TTSProvider):
    """Smallest.ai Lightning v3.1."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["SMALLEST_API_KEY"]

    @property
    def name(self) -> str:
        return f"smallest/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        resp = requests.post(
            f"https://api.smallest.ai/waves/v1/{_MODEL}/get_speech",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "text": text,
                "voice_id": voice_id,
                "output_format": "wav",
                "sample_rate": 24000,
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content, "wav"
