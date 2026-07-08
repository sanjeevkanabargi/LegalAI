"""API Gateway configuration settings."""

import os
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class ServiceConfig(BaseSettings):
    """Service configuration for the API Gateway."""

    name: str = "api-gateway"
    version: str = "0.1.0"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False


class RoutesConfig(BaseSettings):
    """Service routing configuration."""

    auth_service_url: str = Field(default="http://auth-service:8001")
    ai_orchestrator_url: str = Field(default="http://ai-orchestrator:8002")
    search_service_url: str = Field(default="http://search-service:8003")
    embedding_service_url: str = Field(default="http://embedding-service:8004")
    crawler_service_url: str = Field(default="http://crawler-service:8005")
    metadata_service_url: str = Field(default="http://metadata-service:8006")
    document_service_url: str = Field(default="http://document-service:8007")
    observability_service_url: str = Field(default="http://observability-service:8008")


class Settings(BaseSettings):
    """Main settings class for the API Gateway."""

    # Server configuration
    service: ServiceConfig = ServiceConfig()
    routes: RoutesConfig = RoutesConfig()

    # Rate limiting
    rate_limit_requests_per_minute: int = 60
    rate_limit_requests_per_hour: int = 1000

    # Circuit breaker
    circuit_breaker_failure_threshold: int = 5
    circuit_breaker_timeout_seconds: int = 60

    # Retry configuration
    retry_max_attempts: int = 3
    retry_wait_min_seconds: float = 1.0
    retry_wait_max_seconds: float = 10.0

    # OpenTelemetry
    otel_enabled: bool = True
    otel_endpoint: str = Field(default="http://tempo:4317")
    otel_service_name: str = "legal-ai-api-gateway"

    # JWT configuration
    jwt_secret_key: str = Field(default=os.getenv("JWT_SECRET_KEY", ""))
    jwt_algorithm: str = "HS256"
    jwt_audience: str = "legal-ai-users"
    jwt_issuer: str = "legal-ai-auth"

    # Logging
    log_level: str = "INFO"
    log_json: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"