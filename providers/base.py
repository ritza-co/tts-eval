from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class Voice:
    id: str
    name: str
    gender: str = "?"
    language: str = "en"
    notes: str = ""


class TTSProvider(ABC):
    """
    Base class for all TTS providers.

    Implement name, voices, and generate(). The generate() method
    receives the text and a voice_id from this provider's voices list,
    and returns (audio_bytes, file_extension). Providers that do not
    support the instructions parameter should silently ignore it.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Short human-readable identifier, e.g. 'openai/gpt-4o-mini-tts'."""

    @property
    @abstractmethod
    def voices(self) -> list[Voice]:
        """Full list of voices this provider supports."""

    @property
    def default_voices(self) -> list[Voice]:
        """Voices used when the caller does not specify a subset."""
        return self.voices

    @abstractmethod
    def generate(
        self,
        text: str,
        voice_id: str,
        *,
        instructions: str | None = None,
    ) -> tuple[bytes, str]:
        """
        Synthesise text with voice_id.

        Returns (audio_bytes, extension) where extension is 'mp3', 'wav', etc.
        Raise on any API error — the caller handles retries/logging.
        """
