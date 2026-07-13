# Configuration

## Environment Variables

### Database

| Variable | Required | Default | Purpose | Used By |
|----------|----------|---------|---------|---------|
| `POSTGRES_USER` | No | `legalai` | Database user | All services |
| `POSTGRES_PASSWORD` | Yes | - | Database password | All services |
| `POSTGRES_DB` | No | `legalai` | Database name | All services |
| `POSTGRES_PORT` | No | `5432` | Database port | All services |

### Object Storage

| Variable | Required | Default | Purpose | Used By |
|----------|----------|---------|---------|---------|
| `MINIO_USER` | No | `minioadmin` | MinIO user | Crawler, Document Service |
| `MINIO_PASSWORD` | Yes | - | MinIO password | Crawler, Document Service |

### Orchestration

| Variable | Required | Default | Purpose | Used By |
|----------|----------|---------|---------|---------|
| `AIRFLOW_FERNET_KEY` | No | - | Airflow encryption | Airflow |
| `AIRFLOW_USER` | No | `airflow` | Airflow UI user | Airflow |
| `AIRFLOW_PASSWORD` | Yes | - | Airflow UI password | Airflow |

### Monitoring

| Variable | Required | Default | Purpose | Used By |
|----------|----------|---------|---------|---------|
| `GRAFANA_USER` | No | `admin` | Grafana admin user | Monitoring |
| `GRAFANA_PASSWORD` | Yes | - | Grafana admin password | Monitoring |

### API Keys

| Variable | Required | Default | Purpose | Used By |
|----------|----------|---------|---------|---------|
| `GEMINI_API_KEY` | Yes* | - | Google AI API key | AI Orchestrator, Embedding |
| `OLLAMA_API_KEY` | No | - | Ollama API key | Optional |
| `OLLAMA_URL` | No | `http://localhost:11434` | Ollama server URL | AI Orchestrator, Embedding |

### Service URLs

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `DATABASE_URL` | No | `postgresql://legalai:legalai@postgres:5432/legalai` | PostgreSQL connection |
| `REDIS_URL` | No | `redis://redis:6379` | Redis connection |
| `QDRANT_URL` | No | `http://qdrant:6333` | Qdrant connection |
| `MINIO_URL` | No | `http://minio:9000` | MinIO connection |

### JWT Configuration (Auth Service)

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `JWT_SECRET_KEY` | Yes | - | Token signing |
| `JWT_ALGORITHM` | No | `HS256` | Signing algorithm |
| `JWT_ACCESS_EXPIRE_MINUTES` | No | `30` | Access token TTL |
| `JWT_REFRESH_EXPIRE_DAYS` | No | `7` | Refresh token TTL |

### OAuth (Auth Service)

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `GOOGLE_CLIENT_ID` | No | - | Google OAuth client |
| `GOOGLE_CLIENT_SECRET` | No | - | Google OAuth secret |

### LLM Configuration (AI Orchestrator)

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `LLM_DEFAULT_PROVIDER` | No | `gemini` | Default LLM |
| `LLM_MAX_CONTEXT_TOKENS` | No | `8192` | Max tokens |
| `GEMINI_MODEL` | No | `gemini-1.5-flash` | Gemini model |
| `OLLAMA_MODEL` | No | `llama3.1` | Ollama model |

## Configuration Loading

Services load configuration via pydantic-settings:

```python
# Example: services/ai-orchestrator/app/config/settings.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gemini_api_key: str = Field(default=os.getenv("GEMINI_API_KEY", ""))
    redis_url: str = Field(default=os.getenv("REDIS_URL", "redis://localhost:6379"))

    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"
```

## Secrets Management

- **Development**: `.env` file (gitignored)
- **Production**: Environment variables or secret managers
- **CI/CD**: GitHub Secrets or similar

## Service-Specific Configuration Files

| Service | Config File |
|---------|-------------|
| AI Orchestrator | `services/ai-orchestrator/app/config/settings.py` |
| Search Service | `services/search-service/app/config/settings.py` |
| Auth Service | `services/auth-service/app/config/settings.py` |
| Embedding Service | `services/embedding-service/app/config/settings.py` |
| API Gateway | `services/api-gateway/app/config/settings.py` |
| Crawler Service | `services/crawler-service/app/config/settings.py` |
| Metadata Service | `services/metadata-service/app/config/settings.py` |
| Document Service | `services/document-service/app/config/settings.py` |
| Observability Service | `services/observability-service/app/config/settings.py` |