"""Health check router for API Gateway."""

import time
from typing import Any

from fastapi import APIRouter, status
from loguru import logger

router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check() -> dict[str, Any]:
    """Health check endpoint."""
    return {"status": "ok", "service": "api-gateway", "timestamp": time.time()}


@router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check() -> dict[str, Any]:
    """Readiness check endpoint for Kubernetes."""
    return {"status": "ready", "service": "api-gateway"}