from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Apunta al .env en la raíz del repositorio
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    PROJECT_NAME: str = "NexusOps AI Agent"
    VERSION: str = "0.1.0"
    DATABASE_URL: str
    GOOGLE_API_KEY: str | None = None
    OPENAI_API_KEY: str | None = None

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()