"""
Provider registry. To add a new provider:
  1. Create providers/<name>.py implementing TTSProvider.
  2. Add it to REGISTRY below.
"""

from .base import TTSProvider, Voice
from .openai import OpenAITTS
from .xai import XaiTTS
from .inworld import InworldTTS
from .gemini import GeminiTTS
from .elevenlabs import ElevenLabsTTS
from .cartesia import CartesiaTTS
from .lmnt import LMNTTTS
from .hume import HumeTTS
from .voxtral import VoxtralTTS
from .rime import RimeTTS
from .smallest import SmallestTTS
from .azure import AzureTTS
from .aws import AWSPollyTTS
from .deepgram import DeepgramTTS
from .groq_orpheus import GroqOrpheusTTS
from .unrealspeech import UnrealSpeechTTS

REGISTRY: dict[str, type[TTSProvider]] = {
    "openai":    OpenAITTS,
    "xai":       XaiTTS,
    "inworld":   InworldTTS,
    "gemini":    GeminiTTS,
    "elevenlabs":ElevenLabsTTS,
    "cartesia":  CartesiaTTS,
    "lmnt":      LMNTTTS,
    "hume":      HumeTTS,
    "voxtral":   VoxtralTTS,
    "rime":      RimeTTS,
    "smallest":  SmallestTTS,
    "azure":     AzureTTS,
    "aws":       AWSPollyTTS,
    "deepgram":  DeepgramTTS,
    "groq":          GroqOrpheusTTS,
    "unrealspeech":  UnrealSpeechTTS,
}


def get_provider(name: str, **kwargs) -> TTSProvider:
    """Instantiate a provider by registry key."""
    if name not in REGISTRY:
        raise ValueError(f"Unknown provider '{name}'. Available: {sorted(REGISTRY)}")
    return REGISTRY[name](**kwargs)
