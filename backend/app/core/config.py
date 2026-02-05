"""
Configuration Management Module

This module uses pydantic-settings to manage application configuration.
It automatically loads environment variables from .env file and provides
type-safe access to configuration values.

Why use pydantic-settings?
- Type validation: Ensures configuration values have correct types
- Environment variable parsing: Automatically converts string env vars to correct types
- Default values: Provides sensible defaults for optional settings
- Documentation: Settings are self-documenting through type hints
"""

from typing import Any
from pydantic import PostgresDsn, field_validator, EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings
    
    All settings can be overridden by environment variables.
    For example, DATABASE_URL env var will override database_url setting.
    """
    
    # API Configuration
    PROJECT_NAME: str = "Operation Management Platform"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False
    
    # Database Configuration
    DATABASE_URL: PostgresDsn
    
    # Security Configuration
    SECRET_KEY: str  # Generate with: openssl rand -hex 32
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS Configuration
    BACKEND_CORS_ORIGINS: list[str] = []
    
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | list[str]) -> list[str]:
        """
        Parse CORS origins from comma-separated string or list.
        
        This allows setting CORS origins as:
        - Environment variable: BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:8080
        - Or as a Python list in code
        """
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list | str):
            return v if isinstance(v, list) else []
        return []
    
    # Admin Configuration (for initial setup)
    FIRST_SUPERUSER_EMAIL: EmailStr | None = None
    FIRST_SUPERUSER_PASSWORD: str | None = None
    
    # Model configuration for pydantic v2
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"  # Ignore extra fields in .env file
    )


# Create a global settings instance
# This is instantiated once and imported throughout the application
settings = Settings()
