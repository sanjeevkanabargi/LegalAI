"""Tests for embedding service endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.anyio
async def test_health_check(async_client: AsyncClient):
    """Test health check endpoint."""
    response = await async_client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.anyio
async def test_embed_text(async_client: AsyncClient, mock_provider):
    """Test text embedding endpoint."""
    response = await async_client.post("/embed", json={"text": "Legal document"})
    assert response.status_code == 200
    data = response.json()
    assert "embedding" in data
    assert len(data["embedding"]) == 768


@pytest.mark.anyio
async def test_embed_batch(async_client: AsyncClient, mock_provider):
    """Test batch embedding endpoint."""
    response = await async_client.post(
        "/embed/batch",
        json={"texts": ["Document 1", "Document 2"]},
    )
    assert response.status_code == 200
    data = response.json()
    assert "embeddings" in data
    assert len(data["embeddings"]) == 2


@pytest.mark.anyio
async def test_get_provider_instance():
    """Test provider instance retrieval."""
    from app.core.providers import get_provider

    provider = get_provider("sentence-transformers")
    assert provider is not None
    assert hasattr(provider, "embed")
    assert hasattr(provider, "embed_batch")
