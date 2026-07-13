"""Hallucination detection for LLM responses."""

import re
from typing import Any


def detect_hallucinations(
    response_text: str,
    context_chunks: list[dict[str, Any]],
) -> dict[str, Any]:
    """Detect potential hallucinations in LLM response.

    Args:
        response_text: LLM response to check
        context_chunks: Original context provided to LLM

    Returns:
        Detection results with flags and suggestions
    """
    context_text = " ".join(
        chunk.get("text", "") for chunk in context_chunks
    ).lower()

    issues = []

    # Check for specific numbers/dates that might be hallucinated
    numbers_pattern = r"(?:\d{4}|19\d{2}|20\d{2})"
    potential_dates = re.findall(numbers_pattern, response_text)

    for date in potential_dates:
        if date.lower() not in context_text:
            issues.append({"type": "unverified_date", "value": date})

    # Check for specific legal references
    legal_refs = re.findall(
        r"(?:Section|Article|Clause|Section|Act)\s+(\d+[a-z]?)",
        response_text,
    )

    for ref in legal_refs:
        ref_lower = ref.lower()
        if ref_lower not in context_text:
            issues.append({"type": "unverified_reference", "value": ref})

    # Check for quotes that might be fabricated
    quotes = re.findall(r'"([^"]+)"', response_text)
    for quote in quotes:
        if quote.lower() not in context_text:
            issues.append({"type": "unverified_quote", "value": quote[:50]})

    return {
        "has_potential_hallucinations": len(issues) > 0,
        "issues": issues,
        "confidence": 1.0 - (len(issues) * 0.1),
    }


def verify_facts(
    response_text: str,
    context_chunks: list[dict[str, Any]],
) -> bool:
    """Verify factual claims against context.

    Args:
        response_text: LLM response
        context_chunks: Source context

    Returns:
        True if facts are verified
    """
    detection = detect_hallucinations(response_text, context_chunks)
    return not detection["has_potential_hallucinations"]
