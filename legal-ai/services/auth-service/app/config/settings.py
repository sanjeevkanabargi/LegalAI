"""Auth service configuration settings."""

import os
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class ServiceConfig(BaseSettings):
    """Service configuration."""

    name: str = "auth-service"
    version: str = "0.1.0"
    host: str = "0.0.0.0"
    port: int = 8001
    debug: bool = False


class JWTConfig(BaseSettings):
    """JWT configuration."""

    secret_key: str = Field(default=os.getenv("JWT_SECRET_KEY", ""))
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    audience: str = "legal-ai-users"
    issuer: str = "legal-ai-auth"


class DatabaseConfig(BaseSettings):
    """Database configuration."""

    url: str = Field(
        default=os.getenv(
            "DATABASE_URL", "postgresql://legalai:legalai@localhost:5432/legalai"
        )
    )
    pool_size: int = 10
    max_overflow: int = 20


class PasswordResetConfig(BaseSettings):
    """Password reset configuration."""

    token_expire_hours: int = 24


class GoogleOAuthConfig(BaseSettings):
    """Google OAuth configuration (future-ready)."""

    client_id: str = Field(default=os.getenv("GOOGLE_OAUTH_CLIENT_ID", ""))
    client_secret: str = Field(default=os.getenv("GOOGLE_OAUTH_CLIENT_SECRET", ""))
    redirect_uri: str = "http://localhost:3000/auth/google/callback"
    enabled: bool = False


class Settings(BaseSettings):
    """Main settings class for the Auth Service."""

    # Server configuration
    service: ServiceConfig = ServiceConfig()

    # Database
    database: DatabaseConfig = DatabaseConfig()

    # JWT configuration
    jwt: JWTConfig = JWTConfig()

    # Password reset
    password_reset: PasswordResetConfig = PasswordResetConfig()

    # Google OAuth (future-ready)
    google_oauth: GoogleOAuthConfig = GoogleOAuthConfig()

    # Redis for session management
    redis_url: str = Field(default=os.getenv("REDIS_URL", "redis://localhost:6379"))

    # Frontend URL for redirects
    frontend_url: str = "http://localhost:3000"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"