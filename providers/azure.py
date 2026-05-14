import os
import requests
from .base import TTSProvider, Voice

_VOICES = [
    Voice("en-US-AvaNeural",    "Ava",    gender="female", notes="Neural, warm, expressive"),
    Voice("en-US-AndrewNeural", "Andrew", gender="male",   notes="Neural, warm, conversational"),
    Voice("en-GB-SoniaNeural",  "Sonia",  gender="female", language="en-GB", notes="British English"),
    Voice("en-GB-RyanNeural",   "Ryan",   gender="male",   language="en-GB", notes="British English"),
]

_DEFAULT_VOICES = ["en-US-AvaNeural", "en-US-AndrewNeural"]

_SSML = """\
<speak version='1.0' xml:lang='{lang}'
       xmlns='http://www.w3.org/2001/10/synthesis'
       xmlns:mstts='https://www.w3.org/2001/mstts'>
    <voice name='{voice}'>{text}</voice>
</speak>"""


class AzureTTS(TTSProvider):
    """Microsoft Azure AI Speech — Neural voices."""

    def __init__(self, api_key: str | None = None, region: str | None = None):
        self._api_key = api_key or os.environ["AZURE_API_KEY"]
        self._region = region or os.environ.get("AZURE_REGION", "eastus")
        self._endpoint = (
            f"https://{self._region}.tts.speech.microsoft.com/cognitiveservices/v1"
        )

    @property
    def name(self) -> str:
        return "azure/neural"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        # Derive xml:lang from voice name pattern "ll-CC-VoiceName" (e.g. fr-FR-DeniseNeural → fr-FR)
        parts = voice_id.split("-")
        lang = f"{parts[0]}-{parts[1]}" if len(parts) >= 3 else "en-US"
        ssml = _SSML.format(voice=voice_id, text=text, lang=lang)
        resp = requests.post(
            self._endpoint,
            headers={
                "Ocp-Apim-Subscription-Key": self._api_key,
                "Content-Type": "application/ssml+xml",
                "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
            },
            data=ssml.encode("utf-8"),
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content, "mp3"
