"""Result ranking and pagination."""

from typing import Any


def rank_results(
    results: list[dict[str, Any]],
    ranking_strategy: str = "combined_score",
) -> list[dict[str, Any]]:
    """Rank search results.

    Args:
        results: Search results to rank
        ranking_strategy: Ranking method (combined_score, recency, relevance)

    Returns:
        Ranked results
    """
    if ranking_strategy == "combined_score":
        # Standard hybrid ranking
        results.sort(key=lambda x: x.get("combined_score", 0), reverse=True)

    elif ranking_strategy == "recency":
        # Sort by date
        results.sort(
            key=lambda x: x.get("created_at", ""),
            reverse=True,
        )

    elif ranking_strategy == "relevance":
        # Pure vector similarity ranking
        results.sort(key=lambda x: x.get("vector_score", 0), reverse=True)

    return results


def paginate(
    results: list[dict[str, Any]],
    page: int = 1,
    page_size: int = 10,
) -> dict[str, Any]:
    """Paginate search results.

    Args:
        results: All results to paginate
        page: Current page (1-indexed)
        page_size: Results per page

    Returns:
        Paginated response with metadata
    """
    start = (page - 1) * page_size
    end = start + page_size

    paginated = results[start:end]
    total = len(results)

    return {
        "results": paginated,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size,
            "has_next": end < total,
            "has_prev": page > 1,
        },
    }
