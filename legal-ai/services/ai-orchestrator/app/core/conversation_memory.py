"""Conversation memory management."""

import json
from typing import Any, Optional

import redis.asyncio as redis


class ConversationMemory:
    """Manage conversation history in Redis."""

    def __init__(self, redis_url: str = "redis://localhost:6379"):
        """Initialize conversation memory."""
        self.redis_client = redis.from_url(redis_url)

    async def save_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: dict[str, Any] = None,
    ) -> None:
        """Save a message to conversation history."""
        message = {
            "role": role,
            "content": content,
            "metadata": metadata or {},
        }

        key = f"conversation:{conversation_id}"
        await self.redis_client.lpush(key, json.dumps(message))
        await self.redis_client.expire(key, 86400)  # 24 hours

    async def get_history(
        self, conversation_id: str, limit: int = 20
    ) -> list[dict[str, Any]]:
        """Get conversation history."""
        key = f"conversation:{conversation_id}"
        messages = await self.redis_client.lrange(key, 0, limit - 1)
        return [json.loads(msg) for msg in messages]

    async def clear_history(self, conversation_id: str) -> None:
        """Clear conversation history."""
        key = f"conversation:{conversation_id}"
        await self.redis_client.delete(key)

    async def get_summary(self, conversation_id: str) -> Optional[str]:
        """Get cached conversation summary."""
        key = f"conversation:{conversation_id}:summary"
        summary = await self.redis_client.get(key)
        return summary.decode() if summary else None

    async def save_summary(self, conversation_id: str, summary: str) -> None:
        """Save conversation summary."""
        key = f"conversation:{conversation_id}:summary"
        await self.redis_client.setex(key, 86400, summary)