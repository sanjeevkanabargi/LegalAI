"""Tests for search service core modules."""

import pytest


def test_rank_results():
    """Test result ranking."""
    from app.core.ranking import rank_results

    results = [
        {"id": "1", "combined_score": 0.5, "vector_score": 0.5},
        {"id": "2", "combined_score": 0.9, "vector_score": 0.9},
        {"id": "3", "combined_score": 0.3, "vector_score": 0.3},
    ]

    ranked = rank_results(results, "combined_score")
    assert ranked[0]["id"] == "2"
    assert ranked[2]["id"] == "3"


def test_pagination():
    """Test pagination."""
    from app.core.ranking import paginate

    results = [{"id": str(i)} for i in range(25)]

    page1 = paginate(results, page=1, page_size=10)
    assert len(page1["results"]) == 10
    assert page1["pagination"]["page"] == 1
    assert page1["pagination"]["has_next"] is True

    page3 = paginate(results, page=3, page_size=10)
    assert len(page3["results"]) == 5


def test_cache_key_generation():
    """Test cache key generation."""
    from app.core.caching import generate_cache_key

    key1 = generate_cache_key("contract law", limit=10)
    key2 = generate_cache_key("contract law", limit=10)
    key3 = generate_cache_key("different query", limit=10)

    assert key1 == key2
    assert key1 != key3


def test_build_filters():
    """Test filter building."""
    from app.core.metadata_search import build_filters

    filters = build_filters(document_type="contract", year=2024)
    assert filters["document_type"] == "contract"
    assert filters["year"] == 2024
    assert "court" not in filters