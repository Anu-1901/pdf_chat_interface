from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    PROJECT_NAME: str = "PDF RAG Chat"
    DEBUG: bool = False

    FARM_BASE_URL: str
    FARM_API_KEY: str
    FARM_DEPLOYMENT_NAME: str
    FARM_API_VERSION: str
    EMBEDDING_DEPLOYMENT_NAME: str
    EMBEDDING_API_VERSION: str

    ADMIN_PASSWORD: str = "changeme"
    JWT_SECRET_KEY: str = "change-this-to-a-random-secret"
    JWT_EXPIRATION_HOURS: int = 24

    CHROMA_PERSIST_DIR: str = "data/chromadb"
    UPLOAD_DIR: str = "data/uploads"
    PDF_CHAT_LIBRARY_DB: str = "data/pdf_chat_library.sqlite3"
    PDF_MAX_UPLOAD_MB: float = 25
    PDF_MAX_TOTAL_UPLOAD_MB: float = 100

    model_config = SettingsConfigDict(
        env_file=str(_PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def chroma_persist_path(self) -> Path:
        p = Path(self.CHROMA_PERSIST_DIR)
        if not p.is_absolute():
            p = _PROJECT_ROOT / p
        return p

    def upload_dir_path(self) -> Path:
        p = Path(self.UPLOAD_DIR)
        if not p.is_absolute():
            p = _PROJECT_ROOT / p
        return p

    def library_db_path(self) -> Path:
        p = Path(self.PDF_CHAT_LIBRARY_DB)
        if not p.is_absolute():
            p = _PROJECT_ROOT / p
        return p

    def max_file_bytes(self) -> int:
        return int(self.PDF_MAX_UPLOAD_MB * 1024 * 1024)

    def max_total_bytes(self) -> int:
        return int(self.PDF_MAX_TOTAL_UPLOAD_MB * 1024 * 1024)


settings = Settings()
