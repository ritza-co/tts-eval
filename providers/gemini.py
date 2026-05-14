import base64
import io
import os
import wave
from .base import TTSProvider, Voice

_VOICES = [
    Voice("Kore",    "Kore",    gender="female", notes="Firm, clear"),
    Voice("Aoede",   "Aoede",   gender="female", notes="Breezy, natural"),
    Voice("Leda",    "Leda",    gender="female", notes="Youthful"),
    Voice("Zephyr",  "Zephyr",  gender="female", notes="Bright"),
    Voice("Puck",    "Puck",    gender="male",   notes="Upbeat, light"),
    Voice("Charon",  "Charon",  gender="male",   notes="Informed, clear"),
    Voice("Fenrir",  "Fenrir",  gender="male",   notes="Excitable"),
    Voice("Orus",    "Orus",    gender="male",   notes="Firm, confident"),
]

_DEFAULT_VOICES = ["Kore", "Puck"]
_MODEL = "gemini-3.1-flash-tts-preview"


class GeminiTTS(TTSProvider):
    """Google Gemini 3.1 Flash TTS — #2 on Artificial Analysis leaderboard."""

    def __init__(self, api_key: str | None = None):
        # Import here so missing google-genai doesn't break the whole registry
        from google import genai
        self._client = genai.Client(api_key=api_key or os.environ["GEMINI_API_KEY"])

    @property
    def name(self) -> str:
        return f"gemini/{_MODEL}"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        from google.genai import types

        # Instructions go inline in the prompt for Gemini TTS
        prompt = f"{instructions}: {text}" if instructions else text

        response = self._client.models.generate_content(
            model=_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_id)
                    )
                ),
            ),
        )

        pcm = response.candidates[0].content.parts[0].inline_data.data

        # Wrap raw PCM (16-bit, 24kHz, mono) in a WAV container
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(pcm)
        return buf.getvalue(), "wav"
