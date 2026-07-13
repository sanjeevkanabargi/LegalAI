# Repository Map

## Top-Level Directories

```
legal-ai/
├── .ai/                   # AI Knowledge Base (THIS DOCUMENTATION)
├── services/              # Backend microservices (Python/FastAPI)
├── frontend/              # Next.js frontend application
├── spark/                 # Apache Spark ETL jobs
├── airflow/               # Airflow DAG definitions
├── shared/                # Shared Python libraries
├── docs/                  # Human documentation
├── helm/                  # Kubernetes Helm charts
├── infra/                 # Terraform infrastructure
├── docker/                # Docker configurations
├── scripts/               # Development scripts
├── tests/                 # Test suites
├── .github/               # GitHub workflows
├── grafana/               # Grafana provisioning
├── prometheus/            # Prometheus configuration
├── tempo/                 # Tempo configuration
├── loki/                  # Loki configuration
├── adr/                   # Architecture Decision Records
├── .venv/                 # Python virtual environment
├── logs/                  # Log files
└── node_modules/          # Node.js dependencies
```

## Services Structure

Each service follows this convention:

```
services/{service-name}/
├── app/
│   ├── main.py           # FastAPI entry point
│   ├── core/             # Business logic modules
│   │   └── __init__.py
│   └── config/           # pydantic-settings configuration
│       └── __init__.py
├── tests/                # Service tests
├── pyproject.toml        # Python project metadata
├── requirements.txt      # Python dependencies
└── README.md             # Service-specific documentation
```

### Service Ownership Matrix

| Service | Owner | Responsibility | Port |
|---------|-------|----------------|------|
| api-gateway | Platform | Routing, rate limiting | 8000 |
| auth-service | Security | Authentication, authorization | 8001 |
| ai-orchestrator | AI | RAG pipeline, chat logic | 8002 |
| search-service | Search | Vector/hybrid search | 8003 |
| embedding-service | AI | Text embedding generation | 8004 |
| crawler-service | Data | Document crawling | 8005 |
| metadata-service | Data | Document metadata CRUD | 8006 |
| document-service | Data | Document CRUD operations | 8007 |
| observability-service | Platform | Health, metrics, monitoring | 8008 |

## Frontend Structure

```
frontend/
├── app/                   # Next.js App Router pages
│   ├── layout.tsx         # Root layout
│   ├── page.tsx           # Home page
│   ├── chat/              # Chat interface
│   ├── search/            # Document search
│   ├── documents/         # Document management
│   ├── dashboard/         # Overview dashboard
│   ├── observability/     # System monitoring
│   ├── settings/          # Configuration
│   ├── admin/             # Admin panel
│   └── history/           # Conversation history
├── components/
│   ├── ui/                # Reusable UI components
│   └── providers/         # Context providers
├── lib/
│   ├── api/               # API client hooks
│   └── store/             # State stores
└── package.json           # Node.js dependencies
```

## Dependency Direction

```mermaid
graph TD
    direction TB
    subgraph "Dependency Flow"
        API[API Gateway] --> AUTH[Auth Service]
        API --> AI[AI Orchestrator]
        API --> SEARCH[Search Service]
        API --> DOCUMENT[Document Service]
        API --> OBS[Observability Service]

        AI --> EMBED[Embedding Service]
        AI --> SEARCH

        EMBED --> QDRANT

        SEARCH --> QDRANT

        CRAWL[Crawler] --> MINIO

        META[Metadata] --> POSTGRES[PostgreSQL]

        DOC --> MINIO
        DOC --> POSTGRES

        SPARK[Spark Jobs] --> POSTGRES
        SPARK --> QDRANT
        SPARK --> MINIO
    end

    style API fill:#e1f5fe
    style AI fill:#f3e5f5
    style SPARK fill:#fff3e0
```

## Module Boundaries

### Auth Module (`auth-service/`)
- **Public**: `/login`, `/signup`, `/refresh`, `/verify`
- **Internal**: JWT generation, password hashing, OAuth flow
- **Dependencies**: PostgreSQL (for user data), Redis (for sessions)

### AI Module (`ai-orchestrator/`)
- **Public**: `/chat`, `/chat/stream`
- **Internal**: RAG pipeline, context building, guardrails, citation generation
- **Dependencies**: Embedding Service, Search Service, Redis (conversation memory)

### Search Module (`search-service/`)
- **Public**: `/search`, `/search/similarity`, `/search/case/{name}`, `/search/judge/{name}`
- **Internal**: BM25 search, vector similarity, result ranking
- **Dependencies**: Qdrant (vector DB), Redis (caching)

### Embedding Module (`embedding-service/`)
- **Public**: `/embed`, `/embed/batch`, `/document/{id}/chunks`
- **Internal**: Provider management (Google, Ollama, Sentence Transformers)
- **Dependencies**: Qdrant (storage), Redis (caching)

### Crawler Module (`crawler-service/`)
- **Public**: `/crawl`, `/status/{job_id}`
- **Internal**: Web crawling, document download
- **Dependencies**: MinIO (storage), Redis (job queue)

### Metadata Module (`metadata-service/`)
- **Public**: `/documents`, `/documents/{id}`, `/stats`
- **Internal**: Metadata CRUD, search
- **Dependencies**: PostgreSQL, Redis

### Document Module (`document-service/`)
- **Public**: `/documents`, `/documents/{id}/download`, `/documents/{id}/view`
- **Internal**: Document CRUD, file management
- **Dependencies**: MinIO, PostgreSQL

### Observability Module (`observability-service/`)
- **Public**: `/health`, `/metrics`, `/logs`, `/system/status`
- **Internal**: Health monitoring, metrics aggregation
- **Dependencies**: Prometheus, Loki