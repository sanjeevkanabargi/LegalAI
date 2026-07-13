"""Conversation summarization."""

from typing import Any

from app.core.llm_providers import get_llm_provider
from app.core.prompt_builder import build_prompt


async def summarize_conversation(
    messages: list[dict[str, Any]],
    max_length: int = 200,
) -> str:
    """Summarize a conversation.

    Args:
        messages: List of conversation messages
        max_length: Maximum summary length

    Returns:
        Conversation summary
    """
    # Build conversation text
    history_text = "\n".join(
        f"{msg['role']}: {msg['content']}" for msg in messages
    )

    # Build summarization prompt
    prompt = build_prompt(
        query=history_text,
        template_name="summarization",
    )

    # Get LLM provider
    provider = get_llm_provider("gemini")

    # Generate summary
    summary = await provider.generate(prompt)

    return summary[:max_length] if len(summary) > max_length else summary


async def incremental_summary(
    existing_summary: str,
    new_messages: list[dict[str, Any]],
) -> str:
    """Create incremental summary from existing and new messages.

    Args:
        existing_summary: Current summary
        new_messages: New messages to add

    Returns:
        Updated summary
    """
    if not new_messages:
        return existing_summary

    prompt = f"""Existing summary: {existing_summary}

New conversation:
{chr(10).join(f"{m['role']}: {m['content']}" for m in new_messages)}

Create an updated summary combining the existing and new content:"""

    provider = get_llm_provider("gemini")
    return await provider.generate(prompt)
