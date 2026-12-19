

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    DATABASE_URL: str | None = None
    DB_USER: str | None = None
    DB_PASSWORD: str | None = None
    DB_HOST: str | None = None
    DB_PORT: int | None = None
    DB_NAME: str | None = None
    SUPABASE_URL: str | None = None
    SUPABASE_KEY: str | None = None
    SUPABASE_BUCKET: str = "logs"
    DOCUMENT_LIMIT: int = Field(
        default=10 * 1024 * 1024, description="Maximum file size for documents (PDF, DOCX) in bytes")
    LOG_TEXT_LIMIT: int = Field(
        default=5 * 1024 * 1024, description="Maximum file size for log and text files in bytes")

    model_config = SettingsConfigDict(
        env_file=(BACKEND_DIR / "app" / ".env", BACKEND_DIR / ".env"),
        extra="ignore",
    )


settings = Settings()
