"""
services/memory_service.py — Per-session conversation memory using LangChain buffers
"""
from langchain.memory import ConversationSummaryBufferMemory, ConversationBufferMemory
from langchain_openai import ChatOpenAI
from config import get_settings

settings = get_settings()

# In-memory store: session_id -> memory object
# In production, replace with Redis-backed store
_sessions: dict[str, object] = {}


def get_or_create_memory(session_id: str):
    """
    Returns existing memory for session_id, or creates a new one.
    Uses ConversationSummaryBufferMemory — keeps recent messages verbatim,
    summarises older ones to save context window space.
    """
    if session_id not in _sessions:
        if settings.llm_provider.lower() == "ollama" or not settings.openai_api_key:
            _sessions[session_id] = ConversationBufferMemory(
                return_messages=True,
                memory_key="chat_history",
            )
        else:
            llm = ChatOpenAI(
                model=settings.openai_model,
                openai_api_key=settings.openai_api_key,
                temperature=0,
            )
            _sessions[session_id] = ConversationSummaryBufferMemory(
                llm=llm,
                max_token_limit=2000,
                return_messages=True,
                memory_key="chat_history",
            )
    return _sessions[session_id]


def get_history(session_id: str) -> list[dict]:
    """Return serialised chat history for a session."""
    if session_id not in _sessions:
        return []
    mem = _sessions[session_id]
    messages = mem.chat_memory.messages
    return [
        {"role": "human" if m.type == "human" else "assistant", "content": m.content}
        for m in messages
    ]


def clear_session(session_id: str) -> None:
    """Delete all memory for a session."""
    if session_id in _sessions:
        del _sessions[session_id]


def list_sessions() -> list[str]:
    return list(_sessions.keys())
