import os
from .base import TTSProvider, Voice

_VOICES = [
    Voice("Joanna",  "Joanna",  gender="female", notes="Neural, American English"),
    Voice("Matthew", "Matthew", gender="male",   notes="Neural, American English"),
    Voice("Amy",     "Amy",     gender="female", language="en-GB", notes="Neural, British English"),
    Voice("Brian",   "Brian",   gender="male",   language="en-GB", notes="Neural, British English"),
]

_DEFAULT_VOICES = ["Joanna", "Matthew"]


class AWSPollyTTS(TTSProvider):
    """Amazon Polly — Neural engine."""

    def __init__(self):
        import boto3
        self._client = boto3.client(
            "polly",
            aws_access_key_id=os.environ["AWS_KEY"],
            aws_secret_access_key=os.environ["AWS_SECRET"],
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
        )

    @property
    def name(self) -> str:
        return "aws/polly-neural"

    @property
    def voices(self) -> list[Voice]:
        return _VOICES

    @property
    def default_voices(self) -> list[Voice]:
        return [v for v in self.voices if v.id in _DEFAULT_VOICES]

    def generate(self, text: str, voice_id: str, *, instructions: str | None = None) -> tuple[bytes, str]:
        response = self._client.synthesize_speech(
            Text=text,
            OutputFormat="mp3",
            VoiceId=voice_id,
            Engine="neural",
        )
        return response["AudioStream"].read(), "mp3"
