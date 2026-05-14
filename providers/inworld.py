import base64
import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("Sarah",    "Sarah",    gender="female"),
    Voice("Ashley",   "Ashley",   gender="female"),
    Voice("Olivia",   "Olivia",   gender="female"),
    Voice("Elizabeth","Elizabeth",gender="female"),
    Voice("Julia",    "Julia",    gender="female"),
    Voice("Priya",    "Priya",    gender="female"),
    Voice("Alex",     "Alex",     gender="male"),
    Voice("Edward",   "Edward",   gender="male"),
    Voice("Mark",     "Mark",     gender="male"),
    Voice("Theodore", "Theodore", gender="male"),
    Voice("Timothy",  "Timothy",  gender="male"),
]

_DEFAULT_VOICES = ["Sarah", "Alex"]
_MODEL = "inworld-tts-1.5-max"


class InworldTTS(TTSProvider):
    """Inworld AI Realtime TTS 1.5 Max — #1 on Artificial Analysis leaderboard."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["INWORLD_API_KEY"]

    @property
    def name(self) -> str:
        return f"inworld/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        resp = requests.post(
            "https://api.inworld.ai/tts/v1/voice",
            headers={
                "Authorization": f"Basic {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "voiceId": voice_id,
                "modelId": _MODEL,
                "text": text,
                "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 24000},
            },
            timeout=30,
        )
        resp.raise_for_status()
        return base64.b64decode(resp.json()["audioContent"]), "mp3"
