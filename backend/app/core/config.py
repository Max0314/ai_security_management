from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI 数据安全治理平台"
    api_prefix: str = "/api"
    root_path: str = ""
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    environment: str = "local"
    database_url: str = "postgresql+psycopg://ai_security:ai_security_dev@127.0.0.1:5432/ai_security"
    max_upload_bytes: int = 5 * 1024 * 1024
    max_extracted_chars: int = 200_000
    regex_timeout_seconds: float = 0.05

    model_config = SettingsConfigDict(env_prefix="AI_SECURITY_", env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
