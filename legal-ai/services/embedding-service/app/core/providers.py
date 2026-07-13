"""Embedding providers for Google, Sentence Transformers, and Ollama."""

import time
from abc import ABC, abstractmethod

from tenacity import retry, stop_after_attempt, wait_exponential


class EmbeddingProvider(ABC):
    """Abstract base class for embedding providers."""

    @abstractmethod
    def embed(self, text: str) -> list[float]:
        """Generate embedding for text."""
        pass

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        pass


class SentenceTransformersProvider(EmbeddingProvider):
    """Sentence Transformers embedding provider."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", **kwargs):
        """Initialize with model name. Ignores extra kwargs like api_key, url, model."""
        self.model_name = model_name
        self._model = None

    def _load_model(self):
        """Lazy load the model."""
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def embed(self, text: str) -> list[float]:
        """Generate embedding for text."""
        model = self._load_model()
        return model.encode(text).tolist()

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        model = self._load_model()
        embeddings = model.encode(texts)
        return [emb.tolist() for emb in embeddings]


class GoogleProvider(EmbeddingProvider):
    """Google AI embedding provider."""

    def __init__(self, api_key: str, model: str = "textembedding-gecko"):
        """Initialize with API key and model."""
        self.api_key = api_key
        self.model = model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def embed(self, text: str) -> list[float]:
        """Generate embedding for text."""
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        result = genai.embed_content(
            model=f"models/{self.model}",
            content=text,
            task_type="retrieval_document",
        )
        return result["embedding"]

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        embeddings = []
        for text in texts:
            embeddings.append(self.embed(text))
            time.sleep(0.1)  # Rate limiting
        return embeddings


class OllamaProvider(EmbeddingProvider):
    """Ollama embedding provider."""

    def __init__(self, url: str = "http://localhost:11434", model: str = "nomic-embed-text"):
        """Initialize with Ollama URL and model."""
        self.url = url
        self.model = model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def embed(self, text: str) -> list[float]:
        """Generate embedding for text."""
        import httpx

        response = httpx.post(
            f"{self.url}/api/embeddings",
            json={"model": self.model, "prompt": text},
            timeout=60.0,
        )
        response.raise_for_status()
        return response.json()["embedding"]

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""

        embeddings = []
        for text in texts:
            embeddings.append(self.embed(text))
        return embeddings


def get_provider(provider_name: str, **kwargs) -> EmbeddingProvider:
    """Get embedding provider by name."""
    providers = {
        "google": GoogleProvider,
        "sentence-transformers": SentenceTransformersProvider,
        "ollama": OllamaProvider,
    }

    if provider_name not in providers:
        raise ValueError(f"Unknown provider: {provider_name}")

    return providers[provider_name](**kwargs)
