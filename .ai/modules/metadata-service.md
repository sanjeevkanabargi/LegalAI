# Metadata Service Module

## Purpose

Manages document metadata in PostgreSQL. Provides CRUD operations for document records.

## Responsibilities

1. **Document Metadata CRUD**: Create, read, update, delete document metadata
2. **Search**: Query documents by various criteria
3. **Statistics**: Generate document statistics

## Public Interfaces

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/documents` | List documents |
| POST | `/documents` | Create document metadata |
| GET | `/documents/{id}` | Get document |
| PATCH | `/documents/{id}` | Update document |
| DELETE | `/documents/{id}` | Delete document |
| GET | `/stats` | Get statistics |

## Dependencies

- **PostgreSQL**: Document metadata storage
- **Redis**: Caching

## Configuration

| Variable | Required | Default |
|----------|----------|---------|
| `DATABASE_URL` | Yes | - |
| `REDIS_URL` | No | `redis://localhost:6379` |

## Known Limitations

- Implementation details to be documented after code review