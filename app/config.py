from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # ── Mistral ──────────────────────────────────────────
    mistral_api_key: str = ""
    mistral_model: str = "mistral-medium-latest"

    # ── ChromaDB ─────────────────────────────────────────
    chroma_persist_dir: str = "./db"

    # ── FastAPI ──────────────────────────────────────────
    api_host: str = "127.0.0.1"
    api_port: int = 8000

    # ── App ──────────────────────────────────────────────
    app_name: str = "MedicalChatbot"
    debug: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.
    Import and call this wherever config values are needed:

        from app.config import get_settings
        settings = get_settings()
        print(settings.mistral_api_key)
    """
    return Settings()