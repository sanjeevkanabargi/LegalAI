# Document Service Module

## Purpose

Manages document CRUD operations. Handles document storage in MinIO and retrieves metadata from PostgreSQL.

## Responsibilities

1. **Document CRUD**: Create, read, update, delete documents
2. **File Storage**: Upload/download documents from MinIO
3. **Document Retrieval**: Fetch documents and their chunks

## Public Interfaces

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/documents` | List documents |
| POST | `/documents` | Upload document |
| GET | `/documents/{id}` | Get document metadata |
| DELETE | `/documents/{id}` | Delete document |
| GET | `/documents/{id}/download` | Download document file |
| GET | `/documents/{id}/view` | View document |

## Dependencies

- **MinIO**: Object storage for document files
- **PostgreSQL**: Document metadata storage

## Configuration

| Variable | Required | Default |
|----------|----------|---------|
| `MINIO_URL` | Yes | - |
| `DATABASE_URL` | Yes | - |

## Known Limitations

- Implementation details to be documented after code review