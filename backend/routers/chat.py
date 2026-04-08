"""
routers/chat.py — Streaming chat with multi-turn memory
"""
import asyncio
import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain.schema import HumanMessage, SystemMessage

from config import get_settings
from services.memory_service import (
    get_or_create_memory,
    get_history,
    clear_session,
    list_sessions,
)
from services.safety_service import moderate_content

settings = get_settings()
router = APIRouter()

SYSTEM_PROMPT = """You are MindBot, an intelligent AI assistant. You are helpful, 
accurate, and concise. You remember the full conversation history. When writing code, 
use markdown code blocks. Be direct and informative."""


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


def _get_chat_llm(streaming: bool = False):
    if settings.llm_provider.lower() == "ollama":
        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=settings.temperature,
        )

    return ChatOpenAI(
        model=settings.openai_model,
        openai_api_key=settings.openai_api_key,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        streaming=streaming,
    )


# ── Streaming endpoint ─────────────────────────────────────────────────────

@router.post("/stream")
async def chat_stream(req: ChatRequest):
    """
    Streaming chat endpoint. Returns Server-Sent Events (SSE).
    Each event is: data: {"token": "...", "done": false}\n\n
    Final event:   data: {"token": "", "done": true}\n\n
    """
    # Moderate input
    moderation = await moderate_content(req.message)
    if moderation["flagged"]:
        async def blocked():
            payload = json.dumps({
                "token": f"⚠️ Message blocked: {', '.join(moderation['categories'])}",
                "done": True,
                "blocked": True,
            })
            yield f"data: {payload}\n\n"
        return StreamingResponse(blocked(), media_type="text/event-stream")

    memory = get_or_create_memory(req.session_id)
    history = memory.chat_memory.messages

    # Build message list
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + history + [
        HumanMessage(content=req.message)
    ]

    llm = _get_chat_llm(streaming=True)

    async def token_stream():
        full_response = ""
        try:
            async for chunk in llm.astream(messages):
                token = chunk.content
                if token:
                    full_response += token
                    payload = json.dumps({"token": token, "done": False})
                    yield f"data: {payload}\n\n"
                    await asyncio.sleep(0)  # Yield control to event loop

            # Save to memory after full response
            memory.chat_memory.add_user_message(req.message)
            memory.chat_memory.add_ai_message(full_response)

            yield f"data: {json.dumps({'token': '', 'done': True})}\n\n"

        except Exception as e:
            error_payload = json.dumps({"error": str(e), "done": True})
            yield f"data: {error_payload}\n\n"

    return StreamingResponse(token_stream(), media_type="text/event-stream")


# ── Non-streaming fallback ─────────────────────────────────────────────────

@router.post("/message")
async def chat_message(req: ChatRequest):
    """Non-streaming chat endpoint."""
    moderation = await moderate_content(req.message)
    if moderation["flagged"]:
        raise HTTPException(
            status_code=400,
            detail=f"Message blocked: {', '.join(moderation['categories'])}"
        )

    memory = get_or_create_memory(req.session_id)
    history = memory.chat_memory.messages

    messages = [SystemMessage(content=SYSTEM_PROMPT)] + history + [
        HumanMessage(content=req.message)
    ]

    llm = _get_chat_llm(streaming=False)

    response = await llm.ainvoke(messages)
    reply = response.content

    memory.chat_memory.add_user_message(req.message)
    memory.chat_memory.add_ai_message(reply)

    return {"reply": reply, "session_id": req.session_id}


# ── History endpoints ──────────────────────────────────────────────────────

@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    return {"session_id": session_id, "messages": get_history(session_id)}


@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    clear_session(session_id)
    return {"status": "cleared", "session_id": session_id}


@router.get("/sessions")
async def list_chat_sessions():
    return {"sessions": list_sessions()}
