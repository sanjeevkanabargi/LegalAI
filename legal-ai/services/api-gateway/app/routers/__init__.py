"""Routers module for API Gateway."""

from .health import router as health_router
from .metrics import router as metrics_router
from .v1_router import router as v1_router

__all__ = ["health_router", "metrics_router", "v1_router"]
