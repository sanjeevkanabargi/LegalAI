"""Tests for document chunking utilities."""

import pytest


def test_chunk_text():
    """Test basic text chunking."""
    from spark.processors.chunker import chunk_text

    text = "This is a test paragraph.\n\n" * 100
    chunks = chunk_text(text, chunk_size=100, chunk_overlap=20)

    assert len(chunks) > 0
    assert all(len(chunk) > 0 for chunk in chunks)


def test_chunk_text_empty():
    """Test chunking empty text."""
    from spark.processors.chunker import chunk_text

    assert chunk_text("") == []
    assert chunk_text(None) == []


def test_get_chunks():
    """Test chunk generation with metadata."""
    from spark.processors.chunker import get_chunks

    text = "This is a test document for chunking. " * 50
    chunks = get_chunks(text, "doc-123", chunk_size=100)

    assert len(chunks) > 0
    assert chunks[0]["document_id"] == "doc-123"
    assert "chunk_index" in chunks[0]
    assert "text" in chunks[0]
    assert "char_count" in chunks[0]
    assert "word_count" in chunks[0]


def test_overlap_chunks():
    """Test overlapping chunks."""
    from spark.processors.chunker import get_overlap_chunks

    text = "A" * 1000
    chunks = get_overlap_chunks(text, "doc-456", chunk_size=100, chunk_overlap=50)

    assert len(chunks) == 10
    # Each chunk should overlap with the next
    for i in range(len(chunks) - 1):
        assert chunks[i]["end_char"] - chunks[i + 1]["start_char"] == 50