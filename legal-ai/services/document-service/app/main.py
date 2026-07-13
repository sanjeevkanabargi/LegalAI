"""Document service main module."""

from fastapi import FastAPI

app = FastAPI(
    title="LegalAI Document Service",
    description="Document CRUD operations service",
    version="0.1.0",
)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "document-service"}
