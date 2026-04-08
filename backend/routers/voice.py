"""
routers/voice.py — Whisper speech-to-text
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from services.whisper_service import transcribe_audio

router = APIRouter()

SUPPORTED_FORMATS = {".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".wav", ".webm"}


@router.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    """
    Transcribe an audio file using OpenAI Whisper.
    Supported formats: mp3, mp4, mpeg, mpga, m4a, wav, webm
    Max size: 25MB
    """
    import os
    ext = os.path.splitext(file.filename)[-1].lower()
    if ext not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format '{ext}'. Supported: {SUPPORTED_FORMATS}"
        )

    audio_bytes = await file.read()
    if len(audio_bytes) > 25 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Max 25MB.")

    result = await transcribe_audio(audio_bytes, file.filename)
    return result
