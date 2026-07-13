"""Guardrails for LLM responses."""

import re
from typing import Any


def apply_guardrails(
    query: str,
    context: str,
    response: str,
) -> dict[str, Any]:
    """Apply guardrails to ensure safe, accurate responses.

    Args:
        query: User's question
        context: Context used for response
        response: LLM response

    Returns:
        Response with guardrail modifications
    """
    issues = []

    # Check for PII (Personal Identifiable Information)
    pii_patterns = [
        (r"\b\d{3}-\d{2}-\d{4}\b", "ssn"),
        (r"\b\d{16}\b", "credit_card"),
        (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "email"),
    ]

    for pattern, pii_type in pii_patterns:
        if re.search(pattern, response):
            issues.append(f"Detected {pii_type} in response")

    # Check for disclaimer necessity
    needs_disclaimer = any(
        word in response.lower()
        for word in ["legal advice", "attorney", "lawyer", "legal opinion"]
    )

    # Ensure response stays within context bounds
    if "I don't have enough information" not in response and len(context) < 100:
        issues.append("Response may exceed context bounds")

    # Add disclaimer if needed
    disclaimer = "\n\n*Note: This is AI-generated information, not legal advice. Consult a qualified attorney for legal decisions.*"

    final_response = response
    if needs_disclaimer and disclaimer not in response:
        final_response = response + disclaimer

    return {
        "response": final_response,
        "guardrails_applied": issues,
        "safe": len(issues) == 0,
    }
