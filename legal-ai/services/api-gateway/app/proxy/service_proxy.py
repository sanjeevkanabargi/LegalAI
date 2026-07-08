"""Service proxy for request routing with circuit breaker and retry logic."""

import json
from typing import Any

import httpx
from fastapi import HTTPException, Request, Response, status
from loguru import logger
from pydantic import BaseModel
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from app.config import settings


class CircuitBreaker:
    """Simple circuit breaker for service calls."""

    def __init__(
        self,
        failure_threshold: int = 5,
        timeout_seconds: int = 60,
    ) -> None:
        self.failure_threshold = failure_threshold
        self.timeout_seconds = timeout_seconds
        self.failure_count = 0
        self.last_failure_time: float | None = None
        self.state: str = "CLOSED"  # CLOSED, OPEN, HALF_OPEN

    def call(self, func: Any, *args: Any, **kwargs: Any) -> Any:
        """Execute function with circuit breaker protection."""
        if self.state == "OPEN":
            import time
            if (
                self.last_failure_time
                and time.time() - self.last_failure_time > self.timeout_seconds
            ):
                self.state = "HALF_OPEN"
            else:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Service temporarily unavailable (circuit breaker open)",
                )

        try:
            result = func(*args, **kwargs)
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = self.last_failure_time or 0.0
            import time
            self.last_failure_time = time.time()
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
            raise e


# Circuit breakers for each service
circuit_breakers: dict[str, CircuitBreaker] = {}


def get_circuit_breaker(service_name: str) -> CircuitBreaker:
    """Get or create circuit breaker for a service."""
    if service_name not in circuit_breakers:
        circuit_breakers[service_name] = CircuitBreaker(
            failure_threshold=settings.circuit_breaker_failure_threshold,
            timeout_seconds=settings.circuit_breaker_timeout_seconds,
        )
    return circuit_breakers[service_name]


class ServiceProxy:
    """Service proxy for routing requests to downstream services."""

    def __init__(self) -> None:
        self.client = httpx.AsyncClient(timeout=30.0)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type(httpx.RequestError),
    )
    async def proxy_request(
        self,
        request: Request,
        service_url: str,
        path: str,
    ) -> Response:
        """Proxy request to downstream service with retry logic."""
        circuit_breaker = get_circuit_breaker(service_url)

        try:
            # Build the target URL
            url = f"{service_url.rstrip('/')}/{path.lstrip('/')}"

            # Forward the request
            response = await self.client.request(
                method=request.method,
                url=url,
                headers=dict(request.headers),
                content=await request.body(),
                params=dict(request.query_params),
            )

            # Return the response
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.headers.get("content-type", "application/json"),
            )
        except httpx.RequestError as e:
            logger.error(f"Request error to {service_url}: {e}")
            circuit_breaker.call(lambda: (_ for _ in ()).throw(e))
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Failed to reach {service_url}",
            )


async def verify_token(token: str) -> dict[str, Any]:
    """Verify JWT token with auth service."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{settings.routes.auth_service_url}/verify",
                headers={"Authorization": f"Bearer {token}"},
            )
            if response.status_code == 200:
                return response.json()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
            )
        except httpx.RequestError as e:
            logger.error(f"Auth service verification failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Auth service unavailable",
            )