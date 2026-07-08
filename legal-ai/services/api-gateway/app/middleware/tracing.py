"""OpenTelemetry tracing middleware for API Gateway."""

from typing import Any

from fastapi import Request, Response
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings


class TracingMiddleware(BaseHTTPMiddleware):
    """Middleware for OpenTelemetry distributed tracing."""

    async def dispatch(self, request: Request, call_next: Any) -> Response:
        """Dispatch request with tracing."""
        if settings.otel_enabled:
            tracer = trace.get_tracer(settings.otel_service_name)
            with tracer.start_as_current_span(f"{request.method} {request.url.path}") as span:
                span.set_attribute("http.method", request.method)
                span.set_attribute("http.url", str(request.url))
                response = await call_next(request)
                span.set_attribute("http.status_code", response.status_code)
                return response
        return await call_next(request)


def setup_tracing() -> None:
    """Set up OpenTelemetry tracing."""
    if settings.otel_enabled:
        provider = TracerProvider(
            resource=Resource(attributes={
                SERVICE_NAME: settings.otel_service_name,
            })
        )
        provider.add_span_processor(
            BatchSpanProcessor(
                OTLPSpanExporter(endpoint=settings.otel_endpoint)
            )
        )
        trace.set_tracer_provider(provider)