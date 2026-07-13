# Database Documentation

## Database Engines

| Database | Purpose | Technology |
|----------|---------|------------|
| PostgreSQL | Relational data (users, documents, metadata) | PostgreSQL 16 |
| Qdrant | Vector embeddings | Qdrant v1.9.0 |

## PostgreSQL Schema

### Tables

The auth-service uses SQLAlchemy models with Alembic migrations.

#### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### Documents Table
```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(255),
    case_name VARCHAR(255),
    judge VARCHAR(255),
    section VARCHAR(255),
    file_path VARCHAR(512),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## ER Diagram

```mermaid
erDiagram
    USERS ||--o{ CONVERSATIONS : "has"
    CONVERSATIONS ||--o{ MESSAGES : "contains"
    DOCUMENTS ||--o{ CHUNKS : "contains"
    
    USERS {
        uuid id PK
        string email
        string password_hash
        timestamp created_at
    }
    
    CONVERSATIONS {
        uuid id PK
        uuid user_id FK
        string title
        timestamp created_at
    }
    
    MESSAGES {
        uuid id PK
        uuid conversation_id FK
        string role
        string content
        timestamp created_at
    }
    
    DOCUMENTS {
        uuid id PK
        string title
        string case_name
        string judge
        string section
        string file_path
    }
    
    CHUNKS {
        uuid id PK
        uuid document_id FK
        string text
        int page
        vector embedding
    }
```

## Qdrant Schema

### Collection: document_embeddings

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Chunk identifier |
| vector | vector(384) | Embedding vector |
| payload | object | Document metadata |

#### Payload Structure

```json
{
    "document_id": "uuid",
    "chunk_text": "text excerpt",
    "case_name": "string",
    "judge": "string",
    "section": "string",
    "page": "integer"
}
```

## Vector Index

- **Similarity Metric**: Cosine
- **Dimensions**: 384 (all-MiniLM-L6-v2)
- **HNSW**: Enabled for fast similarity search

## Migrations

Auth-service uses Alembic for database migrations:

```
services/auth-service/alembic/
├── env.py           # Migration environment
└── versions/        # Migration files
```

## Indexes

### PostgreSQL

- `users.email` - Unique index
- `documents.case_name` - Index for search
- `documents.judge` - Index for search

### Qdrant

- Vector index (HNSW) for similarity search