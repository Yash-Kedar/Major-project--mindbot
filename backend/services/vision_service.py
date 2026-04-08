"""
services/vision_service.py — GPT-4 Vision image understanding & document OCR
"""
import base64
from openai import AsyncOpenAI
from config import get_settings

settings = get_settings()
_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


def _encode_image(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")


async def analyze_image(
    image_bytes: bytes,
    media_type: str,
    prompt: str = "Describe this image in detail.",
) -> dict:
    """
    Analyze an image using GPT-4 Vision.

    Args:
        image_bytes: raw image bytes
        media_type:  e.g. "image/jpeg", "image/png", "image/webp"
        prompt:      custom instruction for the model

    Returns:
        dict with 'description' and 'tokens_used'
    """
    client = _get_client()
    b64 = _encode_image(image_bytes)

    response = await client.chat.completions.create(
        model=settings.openai_vision_model,
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{media_type};base64,{b64}",
                            "detail": "high",    # Use high detail for OCR/documents
                        },
                    },
                    {
                        "type": "text",
                        "text": prompt,
                    },
                ],
            }
        ],
    )

    return {
        "description": response.choices[0].message.content,
        "tokens_used": response.usage.total_tokens if response.usage else None,
    }


async def ocr_document(image_bytes: bytes, media_type: str) -> dict:
    """
    Extract all text from a document image using GPT-4 Vision OCR.
    """
    prompt = (
        "Please perform OCR on this document image. "
        "Extract ALL text exactly as it appears, preserving formatting, "
        "tables, headings, and layout as much as possible. "
        "Output only the extracted text."
    )
    return await analyze_image(image_bytes, media_type, prompt)
