import os
import requests
from .base import TTSProvider, Voice

# Unreal Speech hosts Kokoro-82M in production
_VOICES = [
    Voice("Emily",     "Emily",     gender="female"),
    Voice("Charlotte", "Charlotte", gender="female"),
    Voice("Eleanor",   "Eleanor",   gender="female"),
    Voice("Amelia",    "Amelia",    gender="female"),
    Voice("Ethan",     "Ethan",     gender="male"),
    Voice("Arthur",    "Arthur",    gender="male"),
    Voice("Daniel",    "Daniel",    gender="male"),
    Voice("Oliver",    "Oliver",    gender="male"),
]

_DEFAULT_VOICES = ["Emily", "Ethan"]
_MODEL = "kokoro-82m"


class UnrealSpeechTTS(TTSProvider):
    """Unreal Speech — Kokoro-82M hosted."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["UNREAL_SPEECH_API_KEY"]

    @property
    def name(self) -> str:
        return f"unrealspeech/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        resp = requests.post(
            "https://api.v8.unrealspeech.com/speech",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "Text": text,
                "VoiceId": voice_id,
                "Bitrate": "192k",
                "Speed": "0",
                "Pitch": "1",
                "OutputFormat": "uri",
            },
            timeout=30,
        )
        resp.raise_for_status()
        audio_url = resp.json()["OutputUri"]
        audio = requests.get(audio_url, timeout=30)
        audio.raise_for_status()
        return audio.content, "mp3"
