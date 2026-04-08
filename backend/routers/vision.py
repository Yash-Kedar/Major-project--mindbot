"""
routers/vision.py — GPT-4 Vision image analysis & OCR
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from services.vision_service import analyze_image, ocr_document

router = APIRouter()

SUPPORTED_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}


@router.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    prompt: str = Form(default="Describe this image in detail."),
):
    """Analyze an image with GPT-4 Vision."""
    if file.content_type not in SUPPORTED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image type '{file.content_type}'."
        )
    image_bytes = await file.read()
    result = await analyze_image(image_bytes, file.content_type, prompt)
    return result


@router.post("/ocr")
async def ocr(file: UploadFile = File(...)):
    """Extract all text from a document image using GPT-4 Vision OCR."""
    if file.content_type not in SUPPORTED_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported image type.")
    image_bytes = await file.read()
    result = await ocr_document(image_bytes, file.content_type)
    return result
