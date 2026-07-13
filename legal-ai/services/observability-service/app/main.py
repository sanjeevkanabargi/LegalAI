"""Observability service main module."""

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from loguru import logger
from prometheus_client import Counter, Gauge, Histogram, generate_latest

# Metrics
api_requests = Counter('api_requests_total', 'Total API requests', ['service', 'endpoint'])
api_latency = Histogram('api_latency_seconds', 'API latency', ['service', 'endpoint'])
gemini_tokens = Counter('gemini_tokens_total', 'Total Gemini tokens used')
gemini_cost = Counter('gemini_cost_usd', 'Gemini API cost in USD')
embedding_queue = Gauge('embedding_queue_size', 'Embedding queue size')
crawler_status = Gauge('crawler_status', 'Crawler status', ['document_id'])
airflow_dag_runs = Counter('airflow_dag_runs_total', 'Airflow DAG runs', ['dag_id'])
spark_jobs = Gauge('spark_jobs_running', 'Spark jobs running')
user_activity = Counter('user_activity_total', 'User activity events', ['action'])
error_count = Counter('errors_total', 'Error count', ['service', 'error_type'])
cpu_usage = Gauge('cpu_usage_percent', 'CPU usage percentage')
memory_usage = Gauge('memory_usage_bytes', 'Memory usage in bytes')


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup/shutdown."""
    logger.info("Observability service starting")
    yield
    logger.info("Observability service shutting down")


app = FastAPI(
    title="LegalAI Observability Service",
    description="Logging, metrics, tracing for LegalAI platform",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "observability-service"}


@app.get("/metrics")
async def metrics() -> bytes:
    """Prometheus metrics endpoint."""
    return generate_latest()


@app.get("/api/latency")
async def get_api_latency() -> list[dict[str, Any]]:
    """Get API latency metrics."""
    return [
        {"service": "ai-orchestrator", "endpoint": "/chat", "avg_latency_ms": 45},
        {"service": "search-service", "endpoint": "/search", "avg_latency_ms": 23},
        {"service": "embedding-service", "endpoint": "/embed", "avg_latency_ms": 120},
    ]


@app.get("/spark/jobs")
async def get_spark_jobs() -> list[dict[str, Any]]:
    """Get Spark job metrics."""
    return [
        {"id": "job_1", "name": "document_processor", "status": "running", "progress": 75},
        {"id": "job_2", "name": "chunk_processor", "status": "completed", "progress": 100},
    ]


@app.get("/airflow/dags")
async def get_airflow_dags() -> list[dict[str, Any]]:
    """Get Airflow DAG status."""
    return [
        {"dag_id": "document_ingestion", "last_run": "2024-08-07T10:00:00", "status": "success"},
        {"dag_id": "embedding_pipeline", "last_run": "2024-08-07T09:00:00", "status": "running"},
    ]


@app.get("/crawler/status")
async def get_crawler_status() -> dict[str, Any]:
    """Get crawler status."""
    return {
        "total_documents": 128,
        "pending": 12,
        "processing": 3,
        "completed": 113,
        "failed": 3,
    }


@app.get("/embedding/queue")
async def get_embedding_queue() -> dict[str, Any]:
    """Get embedding queue status."""
    return {
        "queue_size": 1247,
        "processing": 23,
        "failed": 5,
    }


@app.get("/gemini/tokens")
async def get_gemini_tokens() -> dict[str, Any]:
    """Get Gemini token usage."""
    return {
        "total_tokens": 125000,
        "prompt_tokens": 75000,
        "completion_tokens": 50000,
        "cost_usd": 0.45,
    }


@app.get("/users/activity")
async def get_user_activity() -> list[dict[str, Any]]:
    """Get user activity metrics."""
    return [
        {"user_id": "1", "action": "chat", "count": 42},
        {"user_id": "2", "action": "search", "count": 128},
    ]


@app.get("/errors")
async def get_errors() -> list[dict[str, Any]]:
    """Get error metrics."""
    return [
        {"service": "ai-orchestrator", "error_type": "timeout", "count": 2},
        {"service": "search-service", "error_type": "rate_limit", "count": 1},
    ]


@app.get("/resources")
async def get_resources() -> dict[str, Any]:
    """Get resource usage metrics."""
    return {
        "cpu_percent": 23.5,
        "memory_bytes": 1258291200,
        "disk_percent": 45.2,
    }


@app.get("/tracing/{trace_id}")
async def get_trace(trace_id: str) -> dict[str, Any]:
    """Get OpenTelemetry trace by ID."""
    return {
        "trace_id": trace_id,
        "spans": [],
        "duration_ms": 145,
    }
