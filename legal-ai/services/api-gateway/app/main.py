"""API Gateway service main module."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from loguru import logger
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from app.config import settings
from app.middleware import AuthMiddleware, RateLimitMiddleware, TracingMiddleware
from app.middleware.tracing import setup_tracing
from app.routers import health_router, metrics_router, v1_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""
    # Startup
    logger.info(f"Starting {settings.service.name} v{settings.service.version}")
    if settings.otel_enabled:
        setup_tracing()
        FastAPIInstrumentor.instrument_app(app)
    yield
    # Shutdown
    logger.info(f"Shutting down {settings.service.name}")


app = FastAPI(
    title="LegalAI API Gateway",
    description="Unified API entry point for LegalAI services with authentication, rate limiting, and observability",
    version=settings.service.version,
    lifespan=lifespan,
    docs_url="/docs",
    openapi_url="/openapi.json",
    swagger_ui_oauth2_redirect_url="/docs/oauth2-redirect",
)

# Add middleware
app.add_middleware(TracingMiddleware)
app.add_middleware(AuthMiddleware)
app.add_middleware(RateLimitMiddleware)

# Include routers
app.include_router(health_router)
app.include_router(metrics_router)
app.include_router(v1_router)


# Root endpoint redirects to docs
@app.get("/")
async def root() -> Response:
    """Redirect root to Swagger documentation."""
    return Response(
        content='<script>window.location.href="/docs"</script>',
        media_type="text/html",
    )
