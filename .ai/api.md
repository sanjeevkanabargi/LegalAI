# API Documentation

## Authentication

All protected endpoints require JWT token in Authorization header.

```
Authorization: Bearer <jwt_token>
```

## API Gateway (Port 8000)

### Routes

All backend services are accessed through the API Gateway at `/api/v1/`.

## Auth Service Endpoints (Port 8001)

### POST /signup
Register a new user.

```json
Request:
{
    "email": "user@example.com",
    "password": "securepassword"
}

Response:
{
    "id": "uuid",
    "email": "user@example.com",
    "created_at": "2024-01-01T00:00:00Z"
}
```

### POST /login
Authenticate user and get tokens.

```json
Request:
{
    "email": "user@example.com",
    "password": "securepassword"
}

Response:
{
    "access_token": "string",
    "refresh_token": "string",
    "token_type": "bearer",
    "expires_in": 1800
}
```

### POST /refresh
Refresh expired access token.

```json
Request:
{
    "refresh_token": "string"
}
```

### POST /verify
Verify JWT token.

```json
Request:
{
    "token": "string"
}

Response:
{
    "valid": true,
    "user_id": "uuid",
    "email": "user@example.com"
}
```

## AI Orchestrator Endpoints (Port 8002)

### POST /chat
Chat with AI (non-streaming).

```json
Request:
{
    "query": "What are the key points of this case?",
    "conversation_id": "optional-uuid",
    "provider": "gemini|ollama"
}

Response:
{
    "response": "Based on the documents, the key points are...",
    "citations": [
        {
            "document_id": "doc-123",
            "page": 5,
            "text": "Excerpt from document..."
        }
    ],
    "hallucination_check": {
        "detected": false,
        "confidence": 0.95
    },
    "guardrails_applied": ["content_filter", "disclaimer"]
}
```

### POST /chat/stream
Chat with AI (streaming).

Returns Server-Sent Events (SSE) with response chunks.

## Search Service Endpoints (Port 8003)

### POST /search
Hybrid search (text + vector).

```json
Request:
{
    "query": "accident related cases",
    "vector": null,
    "limit": 10,
    "page": 1,
    "filters": {
        "case_name": "optional",
        "judge": "optional"
    }
}

Response:
{
    "results": [
        {
            "id": "chunk-123",
            "score": 0.95,
            "payload": {
                "document_id": "doc-456",
                "chunk_text": "...",
                "case_name": "Case Name",
                "judge": "Judge Name",
                "section": "Section",
                "page": 1
            }
        }
    ],
    "pagination": {
        "page": 1,
        "page_size": 10,
        "total": 100,
        "total_pages": 10,
        "has_next": true,
        "has_prev": false
    }
}
```

### GET /search/case/{case_name}
Search by case name.

### GET /search/judge/{judge}
Search by judge name.

### GET /search/section/{section}
Search by section.

## Embedding Service Endpoints (Port 8004)

### POST /embed
Generate embedding for text.

```json
Request:
{
    "text": "text to embed"
}

Response:
{
    "embedding": [0.1, 0.2, ...],
    "model": "all-MiniLM-L6-v2",
    "dimensions": 384
}
```

### POST /embed/batch
Generate embeddings for multiple texts.

## Document Service Endpoints (Port 8007)

### GET /documents
List documents.

### POST /documents
Upload document.

### GET /documents/{id}
Get document metadata.

### GET /documents/{id}/download
Download document file.

## Observability Service Endpoints (Port 8008)

### GET /health
Health check.

### GET /system/status
System status overview.

## Error Handling

All services return consistent error format:

```json
{
    "error": {
        "code": "ERROR_CODE",
        "message": "Human-readable error message",
        "details": {}
    }
}
```

Common error codes:
- `AUTH_REQUIRED`: Missing or invalid authentication
- `NOT_FOUND`: Resource not found
- `VALIDATION_ERROR`: Invalid request data
- `INTERNAL_ERROR`: Server error
- `RATE_LIMITED`: Too many requests