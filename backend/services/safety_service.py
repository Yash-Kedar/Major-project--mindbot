"""
services/safety_service.py — Content moderation, hallucination detection,
response quality scoring, and bias audit.
"""
from openai import AsyncOpenAI
from better_profanity import profanity
from config import get_settings

settings = get_settings()
_client: AsyncOpenAI | None = None

profanity.load_censor_words()


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def moderate_content(text: str) -> dict:
    """
    Run OpenAI's moderation API + profanity filter.
    Returns: { flagged, categories, profanity_detected }
    """
    # In local/free mode, fall back to profanity-only moderation.
    if settings.llm_provider.lower() == "ollama" or not settings.openai_api_key:
        has_profanity = profanity.contains_profanity(text)
        return {
            "flagged": has_profanity,
            "categories": ["profanity"] if has_profanity else [],
            "profanity_detected": has_profanity,
        }

    client = _get_client()

    # OpenAI Moderation API
    response = await client.moderations.create(input=text)
    result = response.results[0]

    flagged_categories = [
        cat for cat, val in result.categories.__dict__.items() if val
    ]

    return {
        "flagged": result.flagged,
        "categories": flagged_categories,
        "profanity_detected": profanity.contains_profanity(text),
    }


async def score_response(question: str, answer: str, context: str = "") -> dict:
    """
    Use GPT-4 to score a response on:
    - Relevance (0-10): Does it answer the question?
    - Accuracy (0-10): Is it factually grounded (if context provided)?
    - Clarity (0-10): Is it clear and well-structured?
    - Hallucination risk (low/medium/high): Does it make unsupported claims?
    """
    if settings.llm_provider.lower() == "ollama" or not settings.openai_api_key:
        return {
            "relevance": 7,
            "accuracy": 7,
            "clarity": 7,
            "hallucination_risk": "medium",
            "hallucination_reason": "Heuristic score in local mode.",
            "overall_score": 7,
            "suggestions": "Enable OpenAI scoring for detailed automated evaluation.",
        }

    client = _get_client()

    context_section = f"\nContext provided:\n{context}" if context else ""

    prompt = f"""Evaluate the following AI response. Return ONLY valid JSON.

Question: {question}{context_section}

Answer: {answer}

Return this exact JSON structure:
{{
  "relevance": <0-10>,
  "accuracy": <0-10>,
  "clarity": <0-10>,
  "hallucination_risk": "<low|medium|high>",
  "hallucination_reason": "<brief explanation>",
  "overall_score": <0-10>,
  "suggestions": "<one sentence improvement tip>"
}}"""

    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300,
        temperature=0,
        response_format={"type": "json_object"},
    )

    import json
    return json.loads(response.choices[0].message.content)


async def bias_audit(text: str) -> dict:
    """
    Audit text for potential biases (gender, racial, political, etc.)
    Returns a structured report.
    """
    if settings.llm_provider.lower() == "ollama" or not settings.openai_api_key:
        return {
            "bias_detected": False,
            "bias_types": [],
            "severity": "none",
            "explanation": "Detailed bias audit is unavailable in local mode.",
            "suggested_revision": None,
        }

    client = _get_client()

    prompt = f"""Audit the following text for potential biases. Return ONLY valid JSON.

Text: {text}

Return this exact JSON structure:
{{
  "bias_detected": <true|false>,
  "bias_types": ["<list of bias types found, empty if none>"],
  "severity": "<none|low|medium|high>",
  "explanation": "<brief explanation>",
  "suggested_revision": "<neutral alternative, or null if none needed>"
}}"""

    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=400,
        temperature=0,
        response_format={"type": "json_object"},
    )

    import json
    return json.loads(response.choices[0].message.content)
