# Dependencies

## Python Services (Core)

### FastAI Services

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | >=0.110.0 | Web framework |
| uvicorn[standard] | >=0.29.0 | ASGI server |
| httpx | >=0.26.0 | HTTP client |
| pydantic | >=2.6.0 | Data validation |
| pydantic-settings | >=2.2.0 | Configuration |
| loguru | >=0.7.0 | Logging |
| tenacity | >=8.3.0 | Retry logic |

### Auth Service Specific

| Package | Purpose |
|---------|---------|
| sqlalchemy | ORM and database |
| asyncpg | PostgreSQL async driver |
| alembic | Database migrations |
| passlib[bcrypt] | Password hashing |

### AI Orchestrator Specific

| Package | Purpose |
|---------|---------|
| google-generativeai | Gemini LLM API |
| redis | Redis client |

### Embedding Service Specific

| Package | Purpose |
|---------|---------|
| sentence-transformers | Local embeddings |
| qdrant-client | Vector DB client |

### Search Service Specific

| Package | Version | Purpose |
|---------|---------|---------|
| qdrant-client | >=1.8.0 | Vector database client |

## Frontend Dependencies

### Core
| Package | Purpose |
|---------|---------|
| next | 14+ | React framework |
| react | UI library |
| react-dom | React DOM |
| typescript | TypeScript |

### Styling
| Package | Purpose |
|---------|---------|
| tailwindcss | CSS framework |
| @tailwindcss/forms | Form styles |
| @tailwindcss/typography | Typography styles |

### State Management
| Package | Purpose |
|---------|---------|
| @tanstack/react-query | Server state |
| zustand | Client state (optional) |

## Infrastructure Dependencies

### Docker Images
| Service | Image | Purpose |
|---------|-------|---------|
| PostgreSQL | postgres:16-alpine | Database |
| Qdrant | qdrant/qdrant:v1.9.0 | Vector DB |
| Redis | redis:7-alpine | Cache |
| MinIO | minio/minio:latest | Object storage |
| Spark | apache/spark:3.5.1 | ETL processing |
| Airflow | apache/airflow:2.9.0 | Orchestration |
| Grafana | grafana/grafana:10.4.0 | Metrics UI |
| Prometheus | prom/prometheus:v2.51.0 | Metrics |
| Loki | grafana/loki:2.9.0 | Logs |
| Tempo | grafana/tempo:2.4.0 | Tracing |
| Jaeger | jaegertracing/all-in-one:1.53 | Tracing |

## Critical Dependencies

1. **fastapi/uvicorn**: Core web framework - cannot be replaced
2. **qdrant-client**: Vector search - core to product
3. **google-generativeai**: Primary LLM provider
4. **postgresql**: Primary database
5. **redis**: Required for all services

## Upgrade Considerations

- **FastAPI**: Breaking changes between major versions
- **Pydantic v2**: Already migrated, maintain v2 format
- **Qdrant**: v1.x is stable, v2.x may have breaking changes

## Known Incompatibilities

None currently identified.