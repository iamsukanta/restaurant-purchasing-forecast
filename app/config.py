# ============================================
# FILE: app/config.py
# ============================================
"""Configuration management using Pydantic settings"""

from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    """Application settings"""
    
    # API Keys
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # Database
    database_url: str = os.getenv("DATABASE_URL", "")

    postgres_user: str = os.getenv("POSTGRES_USER", None)
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", None)
    postgres_db: str = os.getenv("POSTGRES_DB", None)
    postgres_host: str = os.getenv("POSTGRES_HOST", None)
    postgres_port: int = int(os.getenv("POSTGRES_PORT", 5432)) if os.getenv("POSTGRES_PORT") else None
    
    # Application
    app_host: str = "0.0.0.0"
    app_port: int = 7860
    debug: bool = True
    
    # Forecasting
    default_forecast_days: int = 7
    max_forecast_days: int = 30
    min_forecast_days: int = 3
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance and synthesize DATABASE_URL from individual POSTGRES variables when present"""
    settings = Settings()

    # If DATABASE_URL is not explicitly set, try to build it from Postgres pieces
    if not settings.database_url:
        user = settings.postgres_user 
        password = settings.postgres_password
        db = settings.postgres_db
        host = settings.postgres_host
        port = settings.postgres_port

        if user and password and db:
            settings.database_url = f"postgresql://{user}:{password}@{host}:{port}/{db}"

    # Strip surrounding quotes/whitespace if present (some env setups include quotes)
    if settings.database_url:
        settings.database_url = settings.database_url.strip().strip("'\"")

    return settings