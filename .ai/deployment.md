# Deployment

## Docker

All services are containerized with Docker.

### Build Commands

```bash
# Build all services
docker compose build

# Build specific service
docker compose build ai-orchestrator

# Start all services
docker compose up -d

# Start specific service
docker compose up -d ai-orchestrator
```

### Docker Images

| Service | Build Context | Dockerfile |
|---------|--------------|------------|
| Backend Services | `services/{service}` | `docker/services.Dockerfile` |
| Frontend | `.` | `docker/frontend.Dockerfile` |

### Network

All services run on `legal-ai-network` (bridge network).

## Docker Compose

### Services

| Service | Required | Purpose |
|---------|----------|---------|
| postgres | Yes | Database |
| qdrant | Yes | Vector DB |
| redis | Yes | Cache |
| minio | Yes | Object storage |
| spark-master | No | ETL processing |
| spark-worker | No | ETL worker |
| airflow | No | Orchestration |
| grafana | No | Metrics UI |
| prometheus | No | Metrics |
| loki | No | Logs |
| tempo | No | Tracing |
| jaeger | No | Tracing |

### Volumes

- `postgres_data` - PostgreSQL data
- `qdrant_data` - Qdrant vectors
- `minio_data` - Document files
- `spark_master_data` - Spark events
- `spark_worker_data` - Spark events
- `airflow_data` - Airflow data
- `grafana_data` - Grafana dashboards
- `prometheus_data` - Metrics data
- `loki_data` - Logs data
- `tempo_data` - Traces data

## Kubernetes

Helm charts in `helm/` for K8s deployment.

```bash
helm install legal-ai ./helm
```

### Helm Values

Key configurable options in `helm/values.yaml`:
- Image repository/tag
- Service ports
- Resource limits
- Ingress configuration

## Terraform

Infrastructure as code in `infra/terraform/`.

### Resources

- Cloud provider configuration
- Kubernetes cluster
- Managed PostgreSQL/Qdrant (in production)

## Environment Variables

Create `.env` from `.env.example`:

```bash
cp .env.example .env
# Edit with your values
```

### Required Secrets

| Variable | Where Used |
|----------|------------|
| `GEMINI_API_KEY` | AI Orchestrator, Embedding Service |
| `POSTGRES_PASSWORD` | All services |
| `MINIO_PASSWORD` | Crawler, Document Service |

## Build Pipeline

### CI/CD (GitHub Actions)

- `.github/workflows/` - CI/CD pipelines
- Automated testing on PR
- Docker image builds
- Security scanning

## Release Strategy

1. Tag releases with semantic versioning
2. Build and push Docker images
3. Update Helm values for version
4. Deploy via Helm

## Rollback Process

```bash
# Docker Compose
docker compose down
docker compose up -d  # Uses cached images

# Kubernetes
helm rollback legal-ai <previous-version>