"""Search service configuration settings."""

import os
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings


class ServiceConfig(BaseSettings):
    """Service configuration."""

    name: str = "search-service"
    version: str = "0.1.0"
    host: str = "0.0.0.0"
    port: int = 8003
    debug: bool = False


class QdrantConfig(BaseSettings):
    """Qdrant configuration."""

    url: str = Field(default=os.getenv("QDRANT_URL", "http://localhost:6333"))
    collection_name: str = "document_embeddings"


class SearchConfig(BaseSettings):
    """Search configuration."""

    default_limit: int = 10
    max_limit: int = 100
    bm25_weight: float = 0.3
    vector_weight: float = 0.7
    cache_ttl: int = 300


class Settings(BaseSettings):
    """Main settings class."""

    service: ServiceConfig = ServiceConfig()
    qdrant: QdrantConfig = QdrantConfig()
    search: SearchConfig = SearchConfig()
    redis_url: str = Field(default=os.getenv("REDIS_URL", "redis://localhost:6379"))

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"