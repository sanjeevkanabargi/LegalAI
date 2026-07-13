"""Crawler service main module."""

from fastapi import FastAPI

app = FastAPI(
    title="LegalAI Crawler Service",
    description="Document crawling and extraction service",
    version="0.1.0",
)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "crawler-service"}
