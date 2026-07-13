"""Auth service main module."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from loguru import logger

from app.config import settings
from app.database import init_db
from app.routers import auth_router, google_oauth_router, users_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""
    # Startup
    logger.info(f"Starting {settings.service.name} v{settings.service.version}")
    await init_db()
    yield
    # Shutdown
    logger.info(f"Shutting down {settings.service.name}")


app = FastAPI(
    title="LegalAI Auth Service",
    description="Authentication and authorization service with JWT, RBAC, and OAuth",
    version=settings.service.version,
    lifespan=lifespan,
    docs_url="/docs",
    openapi_url="/openapi.json",
)

# Include routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(google_oauth_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "auth-service"}


# Root endpoint redirects to docs
@app.get("/")
async def root() -> Response:
    """Redirect root to Swagger documentation."""
    return Response(
        content='<script>window.location.href="/docs"</script>',
        media_type="text/html",
    )
