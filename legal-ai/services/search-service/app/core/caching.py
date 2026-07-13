"""Search result caching with Redis."""

import json
import os
from typing import Any

import redis.asyncio as redis

_redis_client = None


async def get_redis_client():
    """Get or create Redis client."""
    global _redis_client
    if _redis_client is None:
        redis_url = os.getenv("REDIS_URL", "redis://redis:6379")
        _redis_client = redis.from_url(redis_url)
    return _redis_client


async def get_cached_results(cache_key: str) -> list[dict[str, Any]] | None:
    """Get cached search results."""
    try:
        client = await get_redis_client()
        cached = await client.get(f"search:{cache_key}")
        if cached:
            return json.loads(cached)
    except Exception:
        # Redis not available, skip cache
        pass
    return None


async def cache_results(
    cache_key: str,
    results: list[dict[str, Any]],
    ttl: int = 300,
) -> None:
    """Cache search results."""
    try:
        client = await get_redis_client()
        await client.setex(
            f"search:{cache_key}",
            ttl,
            json.dumps(results),
        )
    except Exception:
        # Redis not available, skip caching
        pass


def generate_cache_key(
    query: str,
    filters: dict[str, Any] = None,
    limit: int = 10,
) -> str:
    """Generate cache key from search parameters."""
    key_parts = [query[:50]]  # Limit query length

    if filters:
        sorted_filters = sorted(f"{k}:{v}" for k, v in filters.items())
        key_parts.append("|".join(sorted_filters))

    key_parts.append(f"limit={limit}")

    return ":".join(key_parts)
