"""Tests for AI Orchestrator core modules."""

import pytest


def test_get_llm_provider():
    """Test LLM provider factory."""
    from app.core.llm_providers import get_llm_provider, GeminiProvider, OllamaProvider

    provider = get_llm_provider("gemini", api_key="test-key")
    assert isinstance(provider, GeminiProvider)

    provider = get_llm_provider("ollama", url="http://localhost:11434")
    assert isinstance(provider, OllamaProvider)


def test_context_manager():
    """Test context window management."""
    from app.core.context import ContextManager

    manager = ContextManager(max_tokens=1000)

    # Test token estimation
    assert manager.estimate_tokens("hello world") > 0

    # Test context window building
    chunks = [{"text": "Legal document content"}]
    context = manager.build_context_window([], chunks, "question")
    assert "Legal document content" in context


def test_citation_generation():
    """Test citation generation."""
    from app.core.citation import generate_citations, format_citation_string

    chunks = [
        {"id": "1", "source": "Contract A", "page": 1},
        {"id": "2", "source": "Contract B", "page": 2},
    ]

    citations = generate_citations(chunks, "test response")
    assert len(citations) == 2
    assert citations[0]["source"] == "Contract A"


def test_hallucination_detection():
    """Test hallucination detection."""
    from app.core.hallucination import detect_hallucinations

    chunks = [{"text": "The contract was signed in 2024."}]
    response = "The contract was signed in 2023."

    result = detect_hallucinations(response, chunks)
    assert "has_potential_hallucinations" in result


def test_guardrails():
    """Test guardrails application."""
    from app.core.guardrails import apply_guardrails

    response = apply_guardrails("test", "context", "legal advice")
    assert "response" in response
    assert "guardrails_applied" in response