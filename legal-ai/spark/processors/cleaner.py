"""Text cleaning utilities for document processing."""

import re
from typing import Optional


def clean_text(text: str) -> str:
    """Clean text by removing extra whitespace and normalizing."""
    if not text:
        return ""

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)

    # Remove non-printable characters
    text = re.sub(r"[^\x20-\x7E\u00A0-\u00FF\u0100-\u017F]", "", text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text


def clean_html(html: str) -> str:
    """Clean HTML content and extract plain text."""
    if not html:
        return ""

    # Remove script tags and content
    text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)

    # Remove style tags and content
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)

    # Remove HTML comments
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Decode HTML entities
    text = decode_html_entities(text)

    # Clean up text
    return clean_text(text)


def decode_html_entities(text: str) -> str:
    """Decode common HTML entities."""
    entities = {
        "&amp;": "&",
        "&lt;": "<",
        "&gt;": ">",
        "&quot;": '"',
        "&#39;": "'",
        "&nbsp;": " ",
        "&ndash;": "-",
        "&mdash;": "-",
    }

    for entity, char in entities.items():
        text = text.replace(entity, char)

    return text


def clean_legal_text(text: str) -> str:
    """Clean legal-specific text patterns."""
    if not text:
        return ""

    # Remove page numbers
    text = re.sub(r"\b\d+\s*(?:of|-)\s*\d+\b", "", text, flags=re.IGNORECASE)

    # Remove form feed characters (page breaks)
    text = text.replace("\f", "\n")

    # Remove line numbers (common in legal documents)
    text = re.sub(r"^\s*\d{1,5}\s*[.|)]\s*", "", text, flags=re.MULTILINE)

    # Clean up multiple newlines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return clean_text(text)