"""Retriever for document context."""

from typing import Any

import httpx


async def retrieve_context(
    query: str,
    embedding_service_url: str = "http://embedding-service:8004",
    search_service_url: str = "http://search-service:8003",
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Retrieve relevant document chunks for a query.

    Args:
        query: User's question
        embedding_service_url: Embedding service URL
        search_service_url: Search service URL
        top_k: Number of results to return

    Returns:
        List of relevant document chunks with metadata
    """
    async with httpx.AsyncClient() as client:
        # Get query embedding
        embed_response = await client.post(
            f"{embedding_service_url}/embed",
            json={"text": query},
            timeout=30.0,
        )
        embedding = embed_response.json()["embedding"]

        # Search for similar chunks
        search_response = await client.post(
            f"{search_service_url}/search",
            json={"vector": embedding, "limit": top_k},
            timeout=30.0,
        )

        return search_response.json().get("results", [])


async def retrieve_context_by_document(
    document_id: str,
    embedding_service_url: str = "http://embedding-service:8004",
) -> list[dict[str, Any]]:
    """Retrieve all chunks for a specific document.

    Args:
        document_id: Document ID to retrieve
        embedding_service_url: Embedding service URL

    Returns:
        List of document chunks
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{embedding_service_url}/document/{document_id}/chunks",
            timeout=30.0,
        )
        return response.json().get("chunks", [])
