"""Search service main module."""

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from loguru import logger
from pydantic import BaseModel
from qdrant_client import QdrantClient

from app.config import settings
from app.core.caching import cache_results, generate_cache_key, get_cached_results
from app.core.hybrid_search import hybrid_search
from app.core.metadata_search import metadata_search
from app.core.ranking import paginate, rank_results


class SearchRequest(BaseModel):
    query: str
    vector: list[float] | None = None
    limit: int = 10
    page: int = 1
    ranking_strategy: str = "combined_score"
    filters: dict[str, Any] | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""
    logger.info(f"Starting {settings.service.name} v{settings.service.version}")

    global qdrant_client
    qdrant_client = QdrantClient(url=settings.qdrant.url)

    yield
    logger.info(f"Shutting down {settings.service.name}")


app = FastAPI(
    title="LegalAI Search Service",
    description="Hybrid search service with BM25 and vector similarity",
    version=settings.service.version,
    lifespan=lifespan,
)

qdrant_client: QdrantClient = None


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "search-service"}


@app.post("/search")
async def search(request: SearchRequest) -> dict[str, Any]:
    """Hybrid search endpoint."""
    query = request.query
    vector = request.vector
    limit = request.limit
    page = request.page
    ranking_strategy = request.ranking_strategy
    filters = request.filters

    # Check cache
    cache_key = generate_cache_key(query, filters, limit)
    cached = await get_cached_results(cache_key)
    if cached:
        return paginate(cached, page, limit)

    # Perform hybrid search
    results = await hybrid_search(
        query=query,
        vector=vector,
        limit=limit * 2,  # Get more for pagination
        filters=filters,
    )

    # Rank results
    ranked = rank_results(results, ranking_strategy)

    # Cache results
    await cache_results(cache_key, ranked)

    return paginate(ranked, page, limit)


@app.post("/search/similarity")
async def similarity_search(
    vector: list[float],
    limit: int = 10,
    case_name: str = None,
    judge: str = None,
    section: str = None,
) -> dict[str, Any]:
    """Similarity search endpoint."""
    filters = {}
    if case_name:
        filters["case_name"] = case_name
    if judge:
        filters["judge"] = judge
    if section:
        filters["section"] = section

    results = await hybrid_search(
        query="",
        vector=vector,
        limit=limit,
        filters=filters or None,
    )

    return {"results": results}


@app.get("/search/case/{case_name}")
async def search_by_case(case_name: str, limit: int = 10) -> dict[str, Any]:
    """Search by case name."""
    results = await metadata_search(case_name=case_name, limit=limit)
    return {"results": results}


@app.get("/search/judge/{judge}")
async def search_by_judge(judge: str, limit: int = 10) -> dict[str, Any]:
    """Search by judge name."""
    results = await metadata_search(judge=judge, limit=limit)
    return {"results": results}


@app.get("/search/section/{section}")
async def search_by_section(section: str, limit: int = 10) -> dict[str, Any]:
    """Search by section."""
    results = await metadata_search(section=section, limit=limit)
    return {"results": results}
