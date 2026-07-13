"""Citation generator for document references."""

import re
from typing import Any


def generate_citations(
    context_chunks: list[dict[str, Any]],
    response_text: str,
) -> list[dict[str, Any]]:
    """Generate citations for claims in the response.

    Args:
        context_chunks: Retrieved document chunks
        response_text: LLM response text

    Returns:
        List of citation objects
    """
    citations = []

    for i, chunk in enumerate(context_chunks):
        chunk_id = chunk.get("id", f"chunk_{i}")
        source = chunk.get("source", "Unknown document")
        page = chunk.get("page", None)

        citation = {
            "id": chunk_id,
            "source": source,
            "page": page,
            "relevance": chunk.get("score", 0.0),
        }
        citations.append(citation)

    return citations


def find_claims_without_citations(
    response_text: str,
    citations: list[dict[str, Any]],
) -> list[str]:
    """Find claims in response that lack citations.

    Args:
        response_text: LLM response text
        citations: List of citations

    Returns:
        List of potentially uncited claims
    """
    # Look for numbered patterns that might be claims
    patterns = [
        r"(?:According to|As stated|In \w+).*?[.]",
        r"(?:The|This|These|It).*?(?:is|was|are|were).*?[.]",
        r"(?:Section|Article|Clause) \d+[:.]?",
    ]

    claims = []
    for pattern in patterns:
        matches = re.findall(pattern, response_text, re.IGNORECASE)
        claims.extend(matches)

    return list(set(claims))


def format_citation_string(citations: list[dict[str, Any]]) -> str:
    """Format citations for display.

    Args:
        citations: List of citation objects

    Returns:
        Formatted citation string
    """
    formatted = []
    for c in citations:
        page_str = f", p. {c['page']}" if c.get("page") else ""
        formatted.append(f"[{c['id']}] Source: {c['source']}{page_str}")

    return "\n".join(formatted)
