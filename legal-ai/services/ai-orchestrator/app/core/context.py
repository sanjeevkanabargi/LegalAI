"""Context window management for LLM conversations."""

from typing import Any


class ContextManager:
    """Manage context window for LLM interactions."""

    def __init__(self, max_tokens: int = 8192):
        """Initialize context manager."""
        self.max_tokens = max_tokens

    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for text."""
        # Rough estimation: 1 token ≈ 4 characters
        return len(text) // 4 + 1

    def truncate_context(
        self,
        messages: list[dict[str, Any]],
        context: str,
        query: str,
    ) -> tuple[list[dict[str, Any]], str]:
        """Truncate context to fit within token limits.

        Args:
            messages: Conversation history
            context: Document context
            query: Current query

        Returns:
            Tuple of (truncated messages, truncated context)
        """
        total_tokens = (
            sum(self.estimate_tokens(m["content"]) for m in messages)
            + self.estimate_tokens(context)
            + self.estimate_tokens(query)
        )

        # If within limits, return as-is
        if total_tokens <= self.max_tokens:
            return messages, context

        # Truncate context first
        available_for_context = (
            self.max_tokens - self.estimate_tokens(query) - 1000
        )

        if self.estimate_tokens(context) > available_for_context:
            # Truncate context proportionally
            ratio = available_for_context / self.estimate_tokens(context)
            context = context[: int(len(context) * ratio)]

        return messages, context

    def build_context_window(
        self,
        messages: list[dict[str, Any]],
        context_chunks: list[dict[str, Any]],
        query: str,
    ) -> str:
        """Build optimized context window for LLM.

        Args:
            messages: Conversation history
            context_chunks: Document chunks
            query: Current query

        Returns:
            Formatted context string
        """
        # Extract chunk text
        context_parts = []
        for chunk in context_chunks:
            text = chunk.get("text", "")
            if text:
                context_parts.append(text[:500])  # Limit chunk size

        context = "\n\n".join(context_parts)

        # Truncate if needed
        _, truncated_context = self.truncate_context(messages, context, query)

        return truncated_context
