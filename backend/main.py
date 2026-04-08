"""
main.py — FastAPI application entry point
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routers import chat, rag, voice, vision, agent

settings = get_settings()

# Ensure data directories exist
os.makedirs("./data/faiss_index", exist_ok=True)
os.makedirs("./data/uploads", exist_ok=True)

app = FastAPI(
    title="MindBot API",
    description="Intelligent Conversational AI Assistant — RAG, Voice, Vision, Agents",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router,   prefix="/chat",   tags=["Chat"])
app.include_router(rag.router,    prefix="/rag",    tags=["RAG"])
app.include_router(voice.router,  prefix="/voice",  tags=["Voice"])
app.include_router(vision.router, prefix="/vision", tags=["Vision"])
app.include_router(agent.router,  prefix="/agent",  tags=["Agent"])


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
