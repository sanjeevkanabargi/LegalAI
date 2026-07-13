# Crawler Service Module

## Purpose

Downloads legal documents from the internet. Integrates with MinIO for storage and triggers Spark/Airflow processing.

## Responsibilities

1. **Web Crawling**: Download legal documents from specified sources
2. **Document Storage**: Upload to MinIO object storage
3. **Job Management**: Track crawling jobs and status
4. **Event Publishing**: Notify downstream services of new documents

## Public Interfaces

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/crawl` | Start crawl job |
| GET | `/status/{job_id}` | Get job status |

### Configuration

| Variable | Required | Default |
|----------|----------|---------|
| `MINIO_URL` | No | `http://minio:9000` |
| `REDIS_URL` | No | `redis://localhost:6379` |

## Dependencies

- **MinIO**: Object storage for documents
- **Redis**: Job queue and status tracking

## Known Limitations

- Implementation details to be documented after code review
```
