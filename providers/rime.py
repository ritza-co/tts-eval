import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("celeste",       "Celeste",       gender="female", notes="Clear, natural"),
    Voice("luna",          "Luna",          gender="female", notes="Warm, friendly"),
    Voice("vespera",       "Vespera",       gender="female", notes="Professional"),
    Voice("cove",          "Cove",          gender="male",   notes="Deep, calm"),
    Voice("orion",         "Orion",         gender="male",   notes="Authoritative"),
    Voice("aurelie",       "Aurelie",       gender="female", notes="Native French, France, young adult"),
    Voice("solstice",      "Solstice",      gender="female", notes="Native French, France, young adult"),
    Voice("morel_marianne","Morel Marianne", gender="female", notes="Native French, France, adult"),
    Voice("destin",        "Destin",        gender="male",   notes="Native French, France, young adult"),
    Voice("amarante",      "Amarante",      gender="female", notes="Native French, Montreal"),
]

_FRENCH_VOICES = {"aurelie", "solstice", "morel_marianne", "destin", "amarante"}
_DEFAULT_VOICES = ["celeste", "cove"]
_MODEL = "arcana"


class RimeTTS(TTSProvider):
    """Rime.ai Arcana — highest quality model."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.environ["RIME_API_KEY"]

    @property
    def name(self) -> str:
        return f"rime/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        body: dict = {"text": text, "speaker": voice_id, "modelId": _MODEL}
        if voice_id in _FRENCH_VOICES:
            body["lang"] = "fra"
        resp = requests.post(
            "https://users.rime.ai/v1/rime-tts",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
                "Accept": "audio/mp3",
            },
            json=body,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content, "mp3"
