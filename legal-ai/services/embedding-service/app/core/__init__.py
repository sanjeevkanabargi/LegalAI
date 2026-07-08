"""Embedding service core package."""

from spark.embedding.providers import EmbeddingProvider, GoogleProvider, SentenceTransformersProvider, OllamaProvider

__all__ = [
    "EmbeddingProvider",
    "GoogleProvider",
    "SentenceTransformersProvider",
    "OllamaProvider",
]