import os
from openai import OpenAI
from .base import TTSProvider, Voice


_MODELS: dict[str, dict] = {
    "gpt-4o-mini-tts": {
        "voices": [
            Voice("alloy",   "Alloy",   gender="female", notes="Neutral, balanced"),
            Voice("ash",     "Ash",     notes="Warm, conversational"),
            Voice("ballad",  "Ballad",  notes="Smooth, melodic — exclusive to this model"),
            Voice("cedar",   "Cedar",   notes="Warm, grounded — exclusive to this model; recommended for realtime"),
            Voice("coral",   "Coral",   gender="female", notes="Warm, friendly, clear"),
            Voice("echo",    "Echo",    gender="male",   notes="Resonant, deep"),
            Voice("fable",   "Fable",   notes="Smooth, expressive"),
            Voice("marin",   "Marin",   gender="female", notes="Fresh, warm — exclusive to this model; recommended for realtime"),
            Voice("nova",    "Nova",    gender="female", notes="Friendly, upbeat"),
            Voice("onyx",    "Onyx",    gender="male",   notes="Deep, authoritative"),
            Voice("sage",    "Sage",    notes="Calm, thoughtful"),
            Voice("shimmer", "Shimmer", notes="Bright, clear, expressive"),
            Voice("verse",   "Verse",   notes="Expressive, dynamic — exclusive to this model"),
        ],
        "supports_instructions": True,
    },
    "tts-1-hd": {
        "voices": [
            Voice("alloy",   "Alloy",   gender="female", notes="Neutral, balanced"),
            Voice("echo",    "Echo",    gender="male",   notes="Resonant, deep"),
            Voice("fable",   "Fable",   notes="Smooth, melodic"),
            Voice("nova",    "Nova",    gender="female", notes="Friendly, upbeat"),
            Voice("onyx",    "Onyx",    gender="male",   notes="Deep, authoritative"),
            Voice("shimmer", "Shimmer", notes="Bright, clear, expressive"),
        ],
        "supports_instructions": False,
    },
}

_DEFAULT_VOICES = ["alloy", "echo", "nova"]


class OpenAITTS(TTSProvider):
    """OpenAI TTS via /v1/audio/speech (not the Realtime API)."""

    def __init__(self, model: str = "gpt-4o-mini-tts", api_key: str | None = None):
        if model not in _MODELS:
            raise ValueError(f"Unknown OpenAI model: {model}. Choose from: {list(_MODELS)}")
        self.model = model
        self._client = OpenAI(api_key=api_key or os.environ["OPENAI_API_KEY"])
        self._meta = _MODELS[model]

    @property
    def name(self) -> str:
        return f"openai/{self.model}"

    @property
    def voices(self) -> list[Voice]:
        return self._meta["voices"]

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(
        self,
        text: str,
        voice_id: str,
        *,
        instructions: str | None = None,
    ) -> tuple[bytes, str]:
        kwargs: dict = {
            "model": self.model,
            "input": text,
            "voice": voice_id,
            "response_format": "mp3",
        }
        if instructions and self._meta["supports_instructions"]:
            kwargs["instructions"] = instructions

        response = self._client.audio.speech.create(**kwargs)
        return response.content, "mp3"
