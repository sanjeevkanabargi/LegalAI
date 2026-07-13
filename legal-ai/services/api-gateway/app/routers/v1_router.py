"""API v1 router for request routing to downstream services."""

from typing import Any

from fastapi import APIRouter, HTTPException, Request, Response, status
from loguru import logger
from starlette.responses import StreamingResponse

from app.config import settings
from app.proxy import ServiceProxy

router = APIRouter(prefix="/api/v1")
proxy = ServiceProxy()


def get_service_url(service_name: str) -> str:
    """Get service URL by name."""
    routes = {
        "auth": settings.routes.auth_service_url,
        "ai": settings.routes.ai_orchestrator_url,
        "search": settings.routes.search_service_url,
        "embedding": settings.routes.embedding_service_url,
        "crawler": settings.routes.crawler_service_url,
        "metadata": settings.routes.metadata_service_url,
        "document": settings.routes.document_service_url,
        "observability": settings.routes.observability_service_url,
    }
    if service_name not in routes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service {service_name} not found",
        )
    return routes[service_name]


async def proxy_streaming(
    request: Request,
    service_name: str,
    path: str,
) -> StreamingResponse:
    """Proxy streaming responses from downstream services."""
    service_url = get_service_url(service_name)
    url = f"{service_url.rstrip('/')}/{path.lstrip('/')}"

    # Forward request with streaming
    async def stream_response() -> Any:
        async with proxy.client.stream(
            method=request.method,
            url=url,
            headers=dict(request.headers),
            content=await request.body(),
            params=dict(request.query_params),
        ) as response:
            async for chunk in response.aiter_bytes():
                yield chunk

    return StreamingResponse(
        content=stream_response(),
        status_code=status.HTTP_200_OK,
        headers={"content-type": "application/json"},
    )


# Specific route handlers for each service
@router.post("/auth/{path:path}")
async def auth_service_proxy(request: Request, path: str) -> Response:
    """Proxy to auth service."""
    return await proxy.proxy_request(request, settings.routes.auth_service_url, path)


@router.post("/ai/chat/stream")
async def ai_chat_stream_proxy(request: Request) -> StreamingResponse:
    """Proxy streaming chat to AI orchestrator."""
    return await proxy_streaming(request, "ai", "chat/stream")


@router.post("/ai/{path:path}")
async def ai_service_proxy(request: Request, path: str) -> Response:
    """Proxy to AI orchestrator service."""
    return await proxy.proxy_request(request, settings.routes.ai_orchestrator_url, path)


@router.post("/search/{path:path}")
async def search_service_proxy(request: Request, path: str) -> Response:
    """Proxy to search service with streaming support."""
    return await proxy_streaming(request, "search", path)


@router.api_route("/{service_name}/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def route_to_service(
    request: Request,
    service_name: str,
    path: str,
) -> Response:
    """Route request to the appropriate downstream service."""
    service_url = get_service_url(service_name)
    logger.info(f"Routing {request.method} {path} to {service_name} service")

    return await proxy.proxy_request(request, service_url, path)
