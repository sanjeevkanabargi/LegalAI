# Observability Service

Shows how healthy the LegalAI system is - like a dashboard for developers and operators.

## What is observability?

Observability = **Metrics** + **Logs** + **Traces**

- **Metrics** - Numbers about how the system is performing (CPU, memory, request counts)
- **Logs** - Text records of what happened (errors, warnings, info messages)
- **Traces** - Follow a single request through all services (for debugging)

## What does this service do?

1. **Collects metrics** - Counts requests, measures latency, tracks resource usage
2. **Provides dashboards** - Shows data in easy-to-read formats
3. **Tracks costs** - Monitors Gemini API usage and costs
4. **Monitors jobs** - Shows Spark and Airflow pipeline status

## Quick Start

```bash
# Navigate to the service
cd services/observability-service

# Install Python dependencies
pip install -r requirements.txt

# Run the service
uvicorn app.main:app --reload --port 8008

# Test it's working
curl http://localhost:8008/health
# Should return: {"status": "ok", "service": "observability-service"}
```

## API Endpoints

| Endpoint | Method | What it shows |
|----------|--------|---------------|
| `/health` | GET | Check if service is running |
| `/metrics` | GET | Prometheus metrics for Grafana |
| `/api/latency` | GET | How slow each API is |
| `/spark/jobs` | GET | Big data job status |
| `/airflow/dags` | GET | Workflow pipeline status |
| `/crawler/status` | GET | Document download progress |
| `/embedding/queue` | GET | How many docs waiting to be processed |
| `/gemini/tokens` | GET | AI model usage and costs |
| `/users/activity` | GET | How users are using the system |
| `/errors` | GET | What errors are happening |
| `/resources` | GET | CPU, memory, and disk usage |
| `/tracing/{id}` | GET | Follow a request through services |

## Dashboards

### API Latency
Shows how long each service takes to respond:
- `/api/latency` - P95 and P99 latencies

### Spark Jobs
Shows big data processing status:
- `/spark/jobs` - Running, completed, failed jobs

### Airflow DAGs
Shows workflow pipeline status:
- `/airflow/dags` - Document ingestion pipelines

### Crawler Status
Shows document download progress:
- `/crawler/status` - Pending, processing, completed

### Embedding Queue
Shows how many documents are waiting:
- `/embedding/queue` - Queue depth

### Gemini Cost
Shows AI model usage and costs:
- `/gemini/tokens` - Total tokens, cost in USD

### User Activity
Shows how users interact:
- `/users/activity` - Chat, search counts

### Errors
Shows what's going wrong:
- `/errors` - Error counts by service

### Resource Usage
Shows system health:
- `/resources` - CPU %, memory, disk

## What is Prometheus?

Prometheus is a metrics database. It stores numbers over time so you can:
- See graphs of usage
- Set up alerts (email when CPU > 90%)
- Debug performance issues

## What is Grafana?

Grafana creates beautiful graphs from Prometheus data. It shows:
- Real-time dashboards
- Historical trends
- Custom panels and alerts

## What is Loki?

Loki stores and searches log messages. It helps you:
- Find error messages
- Debug issues
- Search across all services

## What is Tempo?

Tempo tracks requests as they move through services. It helps you:
- See which service is slow
- Debug distributed systems
- Follow the path of a request

## For Junior Developers

**Quick tips:**
- All routes are in `app/main.py`
- Metrics use `prometheus_client` library
- Each endpoint returns easy-to-read JSON
- Metrics are automatically collected by Prometheus
- Run tests: `pytest tests/`