"""
services/whisper_service.py — OpenAI Whisper speech-to-text transcription
"""
import os
import tempfile
from openai import AsyncOpenAI
from config import get_settings

settings = get_settings()
_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def transcribe_audio(audio_bytes: bytes, filename: str) -> dict:
    """
    Transcribe audio using OpenAI Whisper.

    Supports: mp3, mp4, mpeg, mpga, m4a, wav, webm
    Max file size: 25MB

    Returns dict with:
      - text: transcribed text
      - language: detected language
      - duration: audio duration in seconds
    """
    client = _get_client()

    # Write to temp file (Whisper API requires a file object)
    suffix = os.path.splitext(filename)[-1] or ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as audio_file:
            transcript = await client.audio.transcriptions.create(
                model=settings.whisper_model,
                file=audio_file,
                response_format="verbose_json",   # Includes language & duration
                timestamp_granularities=["segment"],
            )

        return {
            "text": transcript.text,
            "language": getattr(transcript, "language", "unknown"),
            "duration": getattr(transcript, "duration", None),
        }

    finally:
        os.unlink(tmp_path)
