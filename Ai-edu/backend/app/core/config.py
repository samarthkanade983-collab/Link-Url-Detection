"""Configuration settings for the backend application"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration settings"""
    
    # App Config
    APP_NAME: str = "Educational Platform API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database Config
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "education_platform"
    
    # JWT Config
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS Config
    ALLOWED_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000"
    ]
    
    # API Config
    API_V1_STR: str = "/api/v1"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
