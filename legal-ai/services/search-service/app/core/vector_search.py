"""Vector similarity search using Qdrant."""

from typing import Any, Optional

from qdrant_client import QdrantClient


class VectorSearchService:
    """Vector similarity search service."""

    def __init__(self, url: str = "http://localhost:6333", collection: str = "document_embeddings"):
        """Initialize vector search service."""
        self.client = QdrantClient(url=url)
        self.collection_name = collection

    async def search(
        self,
        vector: list[float],
        limit: int = 10,
        filters: dict[str, Any] = None,
        score_threshold: float = 0.0,
    ) -> list[dict[str, Any]]:
        """Search by vector similarity.

        Args:
            vector: Query embedding vector
            limit: Maximum results
            filters: Metadata filters
            score_threshold: Minimum similarity score

        Returns:
            List of similar document chunks
        """
        search_params = {
            "collection_name": self.collection_name,
            "query_vector": vector,
            "limit": min(limit, 100),
            "with_payload": True,
            "with_vectors": False,
        }

        if filters:
            search_params["query_filter"] = self._build_filter(filters)

        results = self.client.search(**search_params)

        return [
            {
                "id": str(r.id),
                "score": r.score,
                "text": r.payload.get("text", ""),
                "document_id": r.payload.get("document_id", ""),
                **r.payload,
            }
            for r in results
            if r.score >= score_threshold
        ]

    def _build_filter(self, filters: dict[str, Any]) -> Any:
        """Build Qdrant filter from dict."""
        # Simplified filter building
        from qdrant_client.http import models

        conditions = []
        for key, value in filters.items():
            if isinstance(value, list):
                conditions.append(
                    models.FieldCondition(
                        key=key,
                        match=models.MatchAny(any=value),
                    )
                )
            else:
                conditions.append(
                    models.FieldCondition(
                        key=key,
                        match=models.MatchValue(value=value),
                    )
                )

        return models.Filter(must=conditions) if conditions else None


# Module-level instance
_vector_search = None


async def vector_search(
    vector: list[float],
    limit: int = 10,
    filters: dict[str, Any] = None,
) -> list[dict[str, Any]]:
    """Vector similarity search function."""
    global _vector_search
    if _vector_search is None:
        _vector_search = VectorSearchService()
    return await _vector_search.search(vector, limit, filters)