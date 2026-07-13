# Business Rules

## Business Workflows

### 1. Document Ingestion

```mermaid
flowchart TD
    A[Start Crawl] --> B[Fetch Documents]
    B --> C[Store in MinIO]
    C --> D[Queue for Processing]
    D --> E[Spark/Airflow Process]
    E --> F[Extract Text]
    F --> G[Chunk Text]
    G --> H[Generate Embeddings]
    H --> I[Store in Qdrant]
    I --> J[Save Metadata to PostgreSQL]
    J --> K[Complete]
```

### 2. Query Answering (RAG)

```mermaid
flowchart TD
    A[User Query] --> B[Get Embedding]
    B --> C[Vector Search]
    C --> D[Retrieve Context]
    D --> E[Build Prompt]
    E --> F[Call LLM]
    F --> G[Apply Guardrails]
    G --> H[Generate Citations]
    H --> I[Detect Hallucinations]
    I --> J[Return Response]
```

### 3. Authentication Flow

```mermaid
flowchart LR
    A[Login Request] --> B[Validate Credentials]
    B --> C{Valid?}
    C -->|Yes| D[Generate JWT]
    C -->|No| E[Return Error]
    D --> F[Return Tokens]
```

## Validation Rules

### User Registration
- Email must be valid format
- Password must be at least 8 characters
- Email must be unique

### Document Upload
- File type must be PDF or DOCX
- File size limit: TBD
- Required metadata: case_name, judge

### Chat Queries
- Query must not exceed 1000 characters
- Conversation ID must be valid UUID if provided
- Provider must be one of: gemini, ollama

## Domain Concepts

### Document
A legal document (court case, judgment, etc.) with metadata and content.

**Properties**:
- `id`: UUID identifier
- `title`: Document title
- `case_name`: Legal case name
- `judge`: Judge who presided
- `section`: Legal section/court
- `file_path`: Storage location in MinIO

### Chunk
A text segment from a document for embedding and search.

**Properties**:
- `id`: UUID identifier
- `document_id`: Parent document
- `text`: Text content
- `page`: Page number
- `embedding`: Vector representation

### Conversation
A session of user-AI interactions.

**Properties**:
- `id`: UUID identifier
- `user_id`: Owner
- `messages`: List of messages
- `created_at`: Creation timestamp

### Citation
A reference to source document text.

**Properties**:
- `document_id`: Source document
- `page`: Page number
- `text`: Relevant excerpt

## State Transitions

### Document States
```
RAW → PROCESSING → EMBEDDED → INDEXED
```

- **RAW**: Document downloaded, not yet processed
- **PROCESSING**: Spark/Airflow working on it
- **EMBEDDED**: Embeddings generated
- **INDEXED**: Available for search

## Permission Model

### User Roles (Planned)
| Role | Permissions |
|------|-------------|
| User | Query documents, upload documents |
| Admin | All user permissions + system config |
| Viewer | Read-only access |

### API Access
- `/health` - Public (no auth)
- `/chat` - Requires authentication
- `/search` - Requires authentication
- `/documents` - Requires authentication

## Important Assumptions

1. All services run on same Docker network
2. PostgreSQL and Qdrant are the source of truth
3. Redis is ephemeral (can be wiped without data loss)
4. Documents are legal-case focused (India jurisdiction implied)
5. Single-tenant architecture (no tenant isolation currently)