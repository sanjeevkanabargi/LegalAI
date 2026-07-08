"""Prompt builder for AI orchestration."""

from typing import Any, Optional

from app.core.prompt_templates import get_template


def build_prompt(
    query: str,
    context: str = "",
    template_name: str = "legal_assistant",
    system_prompt: str = "",
    conversation_history: list[dict] = None,
    instructions: str = "",
) -> str:
    """Build a prompt for the LLM.

    Args:
        query: User's question
        context: Retrieved context from documents
        template_name: Template to use
        system_prompt: System instructions
        conversation_history: Previous messages
        instructions: Additional instructions

    Returns:
        Formatted prompt string
    """
    template = get_template(template_name)

    # Build conversation history
    history_text = ""
    if conversation_history:
        for msg in conversation_history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_text += f"{role.capitalize()}: {content}\n"

    # Fill template
    prompt = template.format(
        system_prompt=system_prompt or template.default_system,
        context=context,
        query=query,
        instructions=instructions,
        history=history_text,
    )

    return prompt


def build_rag_prompt(
    query: str,
    context_chunks: list[str],
    citations: list[dict],
    template_name: str = "rag",
) -> str:
    """Build a RAG (Retrieval-Augmented Generation) prompt.

    Args:
        query: User's question
        context_chunks: Retrieved document chunks
        citations: Citation metadata
        template_name: Template to use

    Returns:
        Formatted prompt string
    """
    context = "\n\n".join(context_chunks)
    citation_text = "\n".join(
        f"[{c['id']}] {c.get('source', 'Unknown')}" for c in citations
    )

    return build_prompt(
        query=query,
        context=f"Context:\n{context}\nCitations:\n{citation_text}",
        template_name=template_name,
        instructions="Answer based on the provided context. Include citations in your response.",
    )