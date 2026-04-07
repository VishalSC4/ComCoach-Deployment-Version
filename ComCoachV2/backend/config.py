import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
BACKEND_ENV_FILE = BASE_DIR / ".env"

load_dotenv(BACKEND_ENV_FILE, override=False)


class Settings(BaseSettings):
    DATABASE_URL: str = ""
    AWS_ACCESS_KEY: str = ""
    AWS_SECRET_KEY: str = ""
    AWS_BUCKET_NAME: str = "comcoach-uploads-12345"
    AWS_REGION: str = "ap-south-1"
    OPENAI_API_KEY: str = ""
    ADMIN_TOKEN: str = ""
    UPLOAD_DIR: str = str(PROJECT_ROOT / "uploads")
    REPORT_DIR: str = str(PROJECT_ROOT / "reports")

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
