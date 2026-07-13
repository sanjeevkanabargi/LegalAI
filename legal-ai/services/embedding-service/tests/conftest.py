"""Test configuration for embedding service."""

from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def mock_qdrant_client():
    """Mock Qdrant client."""
    with patch("qdrant_client.QdrantClient") as mock:
        yield mock.return_value


@pytest.fixture
def mock_provider():
    """Mock embedding provider."""
    provider = MagicMock()
    provider.embed.return_value = [0.1] * 768
    provider.embed_batch.return_value = [[0.1] * 768, [0.2] * 768]
    yield provider
