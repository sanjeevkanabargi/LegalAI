"""Embedding service main module."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from loguru import logger
from qdrant_client import QdrantClient
from qdrant_client.http import models

from app.config import settings
from app.core.providers import get_provider


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""
    global qdrant_client, embedding_provider

    logger.info(f"Starting {settings.service.name} v{settings.service.version}")

    # Initialize Qdrant client
    qdrant_client = QdrantClient(
        url=settings.qdrant.url,
        prefer_grpc=False,
    )

    # Initialize embedding provider
    embedding_provider = get_provider(
        settings.provider.default_provider,
        api_key=settings.google.api_key,
        model=settings.google.model,
        url=settings.ollama.url,
    )

    # Ensure collection exists
    try:
        qdrant_client.get_collection(
            collection_name=settings.qdrant.collection_name
        )
    except Exception:
        qdrant_client.create_collection(
            collection_name=settings.qdrant.collection_name,
            vectors_config=models.VectorParams(
                size=settings.qdrant.vector_size,
                distance=models.Distance.COSINE,
            ),
        )
        logger.info(f"Created Qdrant collection: {settings.qdrant.collection_name}")

    yield
    logger.info(f"Shutting down {settings.service.name}")


app = FastAPI(
    title="LegalAI Embedding Service",
    description="Text embedding generation service with Google, Ollama, and Sentence Transformers support",
    version=settings.service.version,
    lifespan=lifespan,
    docs_url="/docs",
    openapi_url="/openapi.json",
)

qdrant_client: QdrantClient = None
embedding_provider = None


def get_provider_instance():
    """Get the embedding provider instance."""
    return embedding_provider


def get_qdrant_client():
    """Get the Qdrant client instance."""
    return qdrant_client


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "embedding-service"}


@app.post("/embed")
async def embed_text(text: str) -> dict[str, list[float]]:
    """Generate embedding for text."""
    provider = get_provider_instance()
    embedding = provider.embed(text)
    return {"embedding": embedding}


@app.post("/embed/batch")
async def embed_batch(texts: list[str]) -> dict[str, list[list[float]]]:
    """Generate embeddings for multiple texts."""
    provider = get_provider_instance()
    embeddings = provider.embed_batch(texts)
    return {"embeddings": embeddings}


@app.post("/index")
async def index_document(document_id: str, text: str) -> dict[str, str]:
    """Index document with embedding."""
    client = get_qdrant_client()
    provider = get_provider_instance()

    embedding = provider.embed(text)

    client.upsert(
        collection_name=settings.qdrant.collection_name,
        points=[
            models.PointStruct(
                id=document_id,
                vector=embedding,
                payload={"text": text},
            )
        ],
    )

    return {"status": "indexed", "document_id": document_id}


@app.post("/index/batch")
async def index_batch(documents: list[dict]) -> dict[str, int]:
    """Index multiple documents with embeddings."""
    client = get_qdrant_client()
    provider = get_provider_instance()

    points = []
    for doc in documents:
        embedding = provider.embed(doc["text"])
        points.append(
            models.PointStruct(
                id=doc["id"],
                vector=embedding,
                payload={"text": doc["text"]},
            )
        )

    client.upsert(
        collection_name=settings.qdrant.collection_name,
        points=points,
    )

    return {"indexed_count": len(documents)}


# Root endpoint redirects to docs
@app.get("/")
async def root() -> Response:
    """Redirect root to Swagger documentation."""
    return Response(
        content='<script>window.location.href="/docs"</script>',
        media_type="text/html",
    )
