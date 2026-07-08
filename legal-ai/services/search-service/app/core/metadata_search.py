"""Metadata-based search."""

from typing import Any, Optional

import httpx


async def metadata_search(
    document_type: str = None,
    case_name: str = None,
    judge: str = None,
    section: str = None,
    date_from: str = None,
    date_to: str = None,
    limit: int = 10,
    offset: int = 0,
) -> list[dict[str, Any]]:
    """Search by document metadata.

    Args:
        document_type: Filter by document type
        case_name: Filter by case name
        judge: Filter by judge name
        section: Filter by section
        date_from: Start date filter
        date_to: End date filter
        limit: Max results
        offset: Pagination offset

    Returns:
        List of matching documents
    """
    filters = {}

    if document_type:
        filters["document_type"] = document_type
    if case_name:
        filters["case_name"] = case_name
    if judge:
        filters["judge"] = judge
    if section:
        filters["section"] = section

    async with httpx.AsyncClient() as client:
        # Search in Qdrant with metadata filter
        response = await client.post(
            "http://localhost:6333/collections/document_embeddings/scroll",
            json={
                "limit": limit,
                "offset": offset,
                "filter": filters,
            },
        )

        if response.status_code == 200:
            return response.json().get("result", [])

        return []


def build_filters(
    document_type: str = None,
    case_type: str = None,
    court: str = None,
    year: int = None,
) -> dict[str, Any]:
    """Build metadata filter dict."""
    return {
        k: v
        for k, v in {
            "document_type": document_type,
            "case_type": case_type,
            "court": court,
            "year": year,
        }.items()
        if v is not None
    }