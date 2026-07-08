"""Search result caching with Redis."""

import json
from typing import Any, Optional

import redis.asyncio as redis


_redis_client = None


async def get_cached_results(cache_key: str) -> Optional[list[dict[str, Any]]]:
    """Get cached search results."""
    global _redis_client

    if _redis_client is None:
        _redis_client = redis.from_url("redis://localhost:6379")

    cached = await _redis_client.get(f"search:{cache_key}")
    if cached:
        return json.loads(cached)
    return None


async def cache_results(
    cache_key: str,
    results: list[dict[str, Any]],
    ttl: int = 300,
) -> None:
    """Cache search results."""
    global _redis_client

    if _redis_client is None:
        _redis_client = redis.from_url("redis://localhost:6379")

    await _redis_client.setex(
        f"search:{cache_key}",
        ttl,
        json.dumps(results),
    )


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