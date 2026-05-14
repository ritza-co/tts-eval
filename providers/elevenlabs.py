import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("21m00Tcm4TlvDq8ikWAM", "Rachel",  gender="female", notes="Calm, neutral American"),
    Voice("pNInz6obpgDQGcFmaJgB", "Adam",    gender="male",   notes="Deep, American"),
    Voice("EXAVITQu4vr4xnSDxMaL", "Bella",   gender="female", notes="Soft, American"),
    Voice("VR6AewLTigWG4xSOukaG", "Arnold",  gender="male",   notes="Crisp, American"),
    Voice("ThT5KcBeYPX3keUQqHPh", "Dorothy", gender="female", notes="Pleasant, British"),
    Voice("29vD33N1CtxCmqQRPOHJ", "Drew",    gender="male",   notes="Well-rounded, American"),
]

_DEFAULT_VOICES = ["21m00Tcm4TlvDq8ikWAM", "pNInz6obpgDQGcFmaJgB"]
_MODEL = "eleven_v3"


class ElevenLabsTTS(TTSProvider):
    """ElevenLabs Eleven v3."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["ELEVEN_LABS_API_KEY"]

    @property
    def name(self) -> str:
        return f"elevenlabs/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        body: dict = {
            "text": text,
            "model_id": _MODEL,
            "output_format": "mp3_44100_128",
        }
        if instructions:
            body["voice_settings"] = {"style_exaggeration": 0.5}

        resp = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
            headers={
                "xi-api-key": self._api_key,
                "Content-Type": "application/json",
            },
            json=body,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content, "mp3"
