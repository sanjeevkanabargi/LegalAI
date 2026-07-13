# API Gateway Module

## Purpose

Single entry point for all API requests. Handles routing, authentication, rate limiting, and observability.

## Responsibilities

1. **Request Routing**: Proxy requests to appropriate microservices
2. **Authentication**: JWT validation via middleware
3. **Rate Limiting**: Prevent abuse with configurable limits
4. **Observability**: Distributed tracing, metrics collection
5. **Request Aggregation**: Combine responses from multiple services

## Public Interfaces

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Redirect to Swagger docs |
| GET | `/health` | Health check |
| GET | `/metrics` | Prometheus metrics |
| * | `/api/v1/{path}` | Proxied to backend services |

### Proxy Routes

| Path Prefix | Target Service |
|-------------|---------------|
| `/api/v1/auth/*` | Auth Service (8001) |
| `/api/v1/chat` | AI Orchestrator (8002) |
| `/api/v1/search*` | Search Service (8003) |
| `/api/v1/embed*` | Embedding Service (8004) |
| `/api/v1/crawl*` | Crawler Service (8005) |
| `/api/v1/documents*` | Document Service (8007) |
| `/api/v1/observe*` | Observability Service (8008) |

## Internal Services

### Core Modules

| File | Purpose |
|------|---------|
| `middleware/` | Auth, rate limiting, tracing middleware |
| `proxy/routes.py` | Service proxy configurations |
| `routers/v1.py` | v1 API router |
| `routers/health.py` | Health check endpoints |
| `routers/metrics.py` | Metrics endpoints |

### Middleware

| Middleware | Purpose |
|------------|---------|
| `AuthMiddleware` | JWT token validation |
| `RateLimitMiddleware` | Request rate limiting |
| `TracingMiddleware` | OpenTelemetry tracing |

## Dependencies

```mermaid
graph LR
    GW --> AUTH
    GW --> AI
    GW --> SEARCH
    GW --> EMBED
    GW --> CRAWL
    GW --> DOC
    GW --> OBS
    GW --> PROM[Prometheus]
    GW --> TEMPO[Tempo]
```

## Configuration

| Variable | Required | Default |
|----------|----------|---------|
| `REDIS_URL` | No | `redis://localhost:6379` |
| `DATABASE_URL` | No | - |
| `QDRANT_URL` | No | `http://localhost:6333` |
| `OPENTELEMETRY_ENABLED` | No | `true` |

## Known Limitations

1. **No circuit breaker**: Failed backends just error
2. **No request aggregation**: Each request proxies to single service
3. **No load balancing**: No multiple instances of backend services

## Future Improvements

1. Add circuit breaker pattern for backend calls
2. Implement request/response transformation
3. Add API versioning strategy