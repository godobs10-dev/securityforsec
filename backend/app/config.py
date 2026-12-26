import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./securityforsec.db"
    jwt_secret: str = "development-only-change-this-secret"
    admin_email: str = "admin@example.com"
    cors_origins: str = "http://localhost:5173"
    token_minutes: int = 720
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

def cors_list() -> list[str]:
    return [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
