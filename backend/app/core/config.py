from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LegalLens AI"
    app_env: str = "development"
    auto_create_tables: bool = False
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    database_url: str = Field(
        default_factory=lambda: "sqlite:///"
        + (Path(__file__).resolve().parents[3] / "data" / "legallens.db").as_posix()
    )
    vector_database_url: str = "chroma://localhost:8001"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    ocr_engine: str = "tesseract"
    file_upload_dir: str = "./data/uploads"
    max_file_size_mb: int = 20
    allowed_file_types: str = ".pdf,.docx,.txt,.png,.jpg,.jpeg"
    cors_origins: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
