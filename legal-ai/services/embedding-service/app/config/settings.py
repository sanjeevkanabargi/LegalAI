"""Embedding service configuration settings."""

import os
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings


class ServiceConfig(BaseSettings):
    """Service configuration."""

    name: str = "embedding-service"
    version: str = "0.1.0"
    host: str = "0.0.0.0"
    port: int = 8004
    debug: bool = False


class ProviderConfig(BaseSettings):
    """Embedding provider configuration."""

    default_provider: str = "sentence-transformers"
    batch_size: int = 100
    max_retries: int = 3
    retry_delay: float = 1.0
    embedding_dimension: int = 768


class QdrantConfig(BaseSettings):
    """Qdrant vector database configuration."""

    url: str = Field(default=os.getenv("QDRANT_URL", "http://localhost:6333"))
    collection_name: str = "document_embeddings"
    vector_size: int = 768


class GoogleConfig(BaseSettings):
    """Google AI configuration."""

    api_key: str = Field(default=os.getenv("GEMINI_API_KEY", ""))
    model: str = "textembedding-gecko"


class OllamaConfig(BaseSettings):
    """Ollama configuration."""

    url: str = Field(default=os.getenv("OLLAMA_URL", "http://localhost:11434"))
    model: str = "nomic-embed-text"


class Settings(BaseSettings):
    """Main settings class for the Embedding Service."""

    service: ServiceConfig = ServiceConfig()
    provider: ProviderConfig = ProviderConfig()
    qdrant: QdrantConfig = QdrantConfig()
    google: GoogleConfig = GoogleConfig()
    ollama: OllamaConfig = OllamaConfig()
    redis_url: str = Field(default=os.getenv("REDIS_URL", "redis://localhost:6379"))

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"