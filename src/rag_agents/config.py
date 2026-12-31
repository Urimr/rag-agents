from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration comes from environment variables or the .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://rag:rag@127.0.0.1:5432/rag"
    db_pool_max: int = Field(10, ge=1)

    llm_provider: Literal["ollama", "anthropic"] = "ollama"
    ollama_host: str = "http://127.0.0.1:11434"
    ollama_chat_model: str = "llama3.2:3b"
    ollama_embed_model: str = "nomic-embed-text"
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-sonnet-4-5"

    top_k: int = Field(4, ge=1, le=20)
    min_score: float = Field(0.6, ge=0, le=1)  # chunks less similar than this are ignored
    chunk_size: int = Field(800, ge=100)
    chunk_overlap: int = Field(100, ge=0)
    docs_dir: Path = Path("docs")

    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
