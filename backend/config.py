"""
config.py — Centralised settings loaded from environment / .env file
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Provider selection
    llm_provider: str = "openai"  # openai | ollama

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    openai_vision_model: str = "gpt-4o"
    whisper_model: str = "whisper-1"
    embedding_model: str = "text-embedding-3-small"

    # Ollama
    ollama_base_url: str = "http://ollama:11434"
    ollama_model: str = "llama3.1:8b"
    ollama_embedding_model: str = "nomic-embed-text"

    # Agent tools
    serpapi_key: str = ""

    # Vector store
    faiss_index_path: str = "./data/faiss_index"
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # LLM
    max_tokens: int = 2000
    temperature: float = 0.7
    memory_max_turns: int = 20

    # Server
    cors_origins: str = "http://localhost:5173"
    host: str = "0.0.0.0"
    port: int = 8000

    class Config:
        env_file = ".env"
        extra = "ignore"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
