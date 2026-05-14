import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("diana",  "Diana",  gender="female", notes="Clear, natural"),
    Voice("hannah", "Hannah", gender="female", notes="Warm, friendly"),
    Voice("autumn", "Autumn", gender="female", notes="Smooth"),
    Voice("daniel", "Daniel", gender="male",   notes="Professional"),
    Voice("austin", "Austin", gender="male",   notes="Conversational"),
    Voice("troy",   "Troy",   gender="male",   notes="Deep, calm"),
]

_DEFAULT_VOICES = ["diana", "daniel"]
_MODEL = "canopylabs/orpheus-v1-english"
_MAX_CHARS = 200


class GroqOrpheusTTS(TTSProvider):
    """Groq + Orpheus-3B (Canopy Labs) — LLM-based TTS on Groq LPU hardware.

    Note: 200 character limit per request.
    """

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["GROQ_API_KEY"]

    @property
    def name(self) -> str:
        return "groq/orpheus-3b"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        if len(text) > _MAX_CHARS:
            raise ValueError(f"Groq Orpheus: text exceeds {_MAX_CHARS} char limit ({len(text)} chars)")

        resp = requests.post(
            "https://api.groq.com/openai/v1/audio/speech",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": _MODEL,
                "input": text,
                "voice": voice_id,
                "response_format": "wav",
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content, "wav"
