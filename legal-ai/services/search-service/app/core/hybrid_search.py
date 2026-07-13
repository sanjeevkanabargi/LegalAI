"""Hybrid search combining BM25 and vector search."""

from typing import Any


async def hybrid_search(
    query: str,
    vector: list[float] = None,
    limit: int = 10,
    bm25_weight: float = 0.3,
    vector_weight: float = 0.7,
    filters: dict[str, Any] = None,
) -> list[dict[str, Any]]:
    """Perform hybrid search combining BM25 and vector similarity.

    Args:
        query: Search query text
        vector: Query embedding vector
        limit: Maximum results to return
        bm25_weight: Weight for BM25 scores
        vector_weight: Weight for vector similarity scores
        filters: Metadata filters to apply

    Returns:
        Combined and ranked search results
    """
    # Get BM25 results
    bm25_results = await bm25_search(query, limit, filters)

    # Get vector results
    vector_results = await vector_search(vector, limit, filters)

    # Combine scores
    combined = {}

    for result in bm25_results:
        doc_id = result["id"]
        combined[doc_id] = {
            **result,
            "bm25_score": result.get("score", 0),
            "vector_score": 0,
        }

    for result in vector_results:
        doc_id = result["id"]
        if doc_id in combined:
            combined[doc_id]["vector_score"] = result.get("score", 0)
        else:
            combined[doc_id] = {
                **result,
                "bm25_score": 0,
                "vector_score": result.get("score", 0),
            }

    # Calculate combined score
    for doc_id, result in combined.items():
        combined_score = (
            bm25_weight * result["bm25_score"]
            + vector_weight * result["vector_score"]
        )
        result["combined_score"] = combined_score

    # Sort and return
    sorted_results = sorted(
        combined.values(),
        key=lambda x: x["combined_score"],
        reverse=True,
    )

    return sorted_results[:limit]


async def bm25_search(
    query: str,
    limit: int = 10,
    filters: dict[str, Any] = None,
) -> list[dict[str, Any]]:
    """BM25 keyword search."""
    # Placeholder - would use Elasticsearch or similar
    return []


async def vector_search(
    vector: list[float],
    limit: int = 10,
    filters: dict[str, Any] = None,
) -> list[dict[str, Any]]:
    """Vector similarity search."""
    # Placeholder - would use Qdrant
    return []
