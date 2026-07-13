"""Authentication middleware for API Gateway."""

from typing import Any

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware for JWT authentication forwarding and verification."""

    async def dispatch(self, request: Request, call_next: Any) -> Response:
        """Dispatch request with authentication handling."""
        # Skip authentication for health and metrics endpoints
        if request.url.path in ["/health", "/metrics", "/docs", "/openapi.json"]:
            return await call_next(request)

        # Extract Authorization header
        authorization: str | None = request.headers.get("Authorization")
        if authorization is None:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Missing authorization header"},
            )

        # Verify JWT token
        try:
            token = authorization.replace("Bearer ", "")
            payload = jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=[settings.jwt_algorithm],
                audience=settings.jwt_audience,
                issuer=settings.jwt_issuer,
            )
            # Add user info to request state
            request.state.user = payload
        except JWTError:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid or expired token"},
            )

        # Forward request to downstream service
        return await call_next(request)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting requests."""

    def __init__(self, app: Any) -> None:
        super().__init__(app)
        self.limiter = {}

    async def dispatch(self, request: Request, call_next: Any) -> Response:
        """Dispatch request with rate limiting."""
        # Skip rate limiting for health endpoints
        if request.url.path in ["/health", "/metrics"]:
            return await call_next(request)

        # Get client IP for rate limiting
        client_ip = request.client.host if request.client else "unknown"

        # Simple in-memory rate limiting (use Redis in production)
        # This is a placeholder - implement with slowapi in production
        return await call_next(request)
