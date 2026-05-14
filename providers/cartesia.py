import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("f786b574-daa5-4673-aa0c-cbe3e8534c02", "Katie",   gender="female", notes="American English"),
    Voice("a5136bf9-224c-4d76-b823-52bd5efcffcc", "Jameson", gender="male",   notes="American English"),
    Voice("11af83a2-c848-4988-a5a0-4b58de1e2ab2", "Newsman", gender="male",   notes="Clear, authoritative"),
]

_DEFAULT_VOICES = ["f786b574-daa5-4673-aa0c-cbe3e8534c02", "a5136bf9-224c-4d76-b823-52bd5efcffcc"]
_MODEL = "sonic-3.5"
_API_VERSION = "2025-04-16"


class CartesiaTTS(TTSProvider):
    """Cartesia Sonic 3.5."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["CARTESIA_API_KEY"]

    @property
    def name(self) -> str:
        return f"cartesia/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        resp = requests.post(
            "https://api.cartesia.ai/tts/bytes",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Cartesia-Version": _API_VERSION,
                "Content-Type": "application/json",
            },
            json={
                "model_id": _MODEL,
                "transcript": text,
                "voice": {"mode": "id", "id": voice_id},
                "output_format": {
                    "container": "wav",
                    "encoding": "pcm_s16le",
                    "sample_rate": 24000,
                },
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content, "wav"
