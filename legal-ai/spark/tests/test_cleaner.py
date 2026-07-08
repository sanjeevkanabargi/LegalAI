"""Tests for text cleaning utilities."""

import pytest


def test_clean_text():
    """Test basic text cleaning."""
    from spark.processors.cleaner import clean_text

    text = "  Multiple   spaces  \n\n  and newlines  "
    cleaned = clean_text(text)

    assert cleaned == "Multiple spaces and newlines"


def test_clean_text_empty():
    """Test cleaning empty text."""
    from spark.processors.cleaner import clean_text

    assert clean_text("") == ""
    assert clean_text(None) == ""


def test_clean_html():
    """Test HTML cleaning."""
    from spark.processors.cleaner import clean_html

    html = "<html><body><p>Hello   World</p><script>alert('xss')</script></body></html>"
    cleaned = clean_html(html)

    assert "Hello World" in cleaned
    assert "script" not in cleaned.lower()
    assert "alert" not in cleaned.lower()


def test_clean_html_entities():
    """Test HTML entity decoding."""
    from spark.processors.cleaner import decode_html_entities

    text = "Hello &amp; welcome &lt;to&gt; LegalAI"
    decoded = decode_html_entities(text)

    assert "&" in decoded
    assert "<" in decoded
    assert ">" in decoded


def test_clean_legal_text():
    """Test legal-specific text cleaning."""
    from spark.processors.cleaner import clean_legal_text

    text = "1. This is line one.\n\n2. This is line two.\nPage 1 of 5"
    cleaned = clean_legal_text(text)

    assert "This is line one" in cleaned
    assert "This is line two" in cleaned