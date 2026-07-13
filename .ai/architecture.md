# LegalAI Architecture

## Overview

LegalAI follows a microservices architecture with a clear separation of concerns. The system processes legal documents through an ETL pipeline and uses RAG (Retrieval-Augmented Generation) to answer questions about documents.

## System Components

### External Services

| Service | Purpose | Technology |
|---------|---------|------------|
| PostgreSQL | Primary relational database | PostgreSQL 16 |
| Qdrant | Vector database for embeddings | Qdrant v1.9.0 |
| Redis | Cache and session store | Redis 7 |
| MinIO | Object storage for documents | MinIO (GCS-compatible) |
| Spark | ETL processing engine | Apache Spark 3.5.1 |
| Airflow | Workflow orchestration | Apache Airflow 2.9.0 |
| Prometheus | Metrics collection | Prometheus v2.51.0 |
| Grafana | Metrics visualization | Grafana 10.4.0 |
| Loki | Log aggregation | Grafana Loki 2.9.0 |
| Tempo | Distributed tracing | Grafana Tempo 2.4.0 |
| Jaeger | Alternative tracing | Jaeger 1.53 |

### Internal Services

```mermaid
graph TB
    subgraph "Frontend"
        FE[Next.js Frontend<br/>Port 3000]
    end

    subgraph "Backend Services"
        AG[API Gateway<br/>Port 8000]
        AU[Auth Service<br/>Port 8001]
        AI[AI Orchestrator<br/>Port 8002]
        SE[Search Service<br/>Port 8003]
        EM[Embedding Service<br/>Port 8004]
        CR[Crawler Service<br/>Port 8005]
        MD[Metadata Service<br/>Port 8006]
        DC[Document Service<br/>Port 8007]
        OB[Observability Service<br/>Port 8008]
    end

    subgraph "External Services"
        PG[(PostgreSQL<br/>Port 5432)]
        QD[(Qdrant<br/>Port 6333)]
        RD[(Redis<br/>Port 6379)]
        MINIO[MinIO<br/>Port 9000/9001]
        SPARK[Apache Spark<br/>Port 8080]
        AF[Airflow<br/>Port 8081]
    end

    subgraph "Observability"
        PROM[Prometheus<br/>Port 9090]
        GRAF[Grafana<br/>Port 3001]
        LOKI[Loki<br/>Port 3100]
        TEMPO[Tempo<br/>Port 3200]
        JAEGER[Jaeger<br/>Port 16686]
    end

    FE --> AG
    AG --> AU
    AG --> AI
    AG --> SE
    AG --> DC
    AG --> OB

    AI --> SE
    AI --> EM
    AI --> RD

    SE --> QD
    SE --> RD

    EM --> QD
    EM --> RD

    CR --> MINIO
    CR --> RD

    MD --> PG
    MD --> RD

    DC --> MINIO
    DC --> PG

    OB --> PROM
    OB --> LOKI
```

## Data Flow

### Document Ingestion Pipeline

```mermaid
sequenceDiagram
    participant CRAWLER as Crawler Service
    participant MINIO as MinIO Object Store
    participant QUEUE as Redis Queue
    participant SPARK as Spark/Airflow
    participant PG as PostgreSQL
    participant QDRANT as Qdrant Vector DB

    CRAWLER->>MINIO: Download & store PDF/DOCX
    CRAWLER->>QUEUE: Publish metadata event
    SPARK->>MINIO: Fetch document
    SPARK->>SPARK: OCR processing
    SPARK->>SPARK: Text extraction
    SPARK->>SPARK: Chunking
    SPARK->>SPARK: Generate embeddings
    SPARK->>PG: Store document metadata
    SPARK->>QDRANT: Store vector embeddings
```

### Query Pipeline (RAG)

```mermaid
sequenceDiagram
    participant USER as User
    participant FE as Frontend
    participant AG as API Gateway
    participant AI as AI Orchestrator
    participant EM as Embedding Service
    participant SE as Search Service
    participant LLM as LLM Provider (Gemini/Ollama)
    participant QDRANT as Qdrant

    USER->>FE: Ask question
    FE->>AG: POST /api/chat
    AG->>AI: Forward request
    AI->>EM: GET embedding for query
    EM-->>AI: Return vector
    AI->>SE: Search similar chunks
    SE->>QDRANT: Vector similarity search
    QDRANT-->>SE: Return matches
    SE-->>AI: Return context chunks
    AI->>AI: Build context window
    AI->>LLM: Generate response
    LLM-->>AI: Stream response
    AI->>AI: Apply guardrails & detect hallucinations
    AI->>AI: Generate citations
    AI-->>AG: Return answer + citations
    AG-->>FE: JSON response
    FE-->>USER: Display answer
```

## Request Lifecycle

```mermaid
flowchart LR
    A[HTTP Request] --> B{Auth Required?}
    B -->|Yes| C[Auth Service<br/>Validate JWT]
    B -->|No| D[API Gateway<br/>Route Request]
    C --> D
    D --> E[Service Handler]
    E --> F[Database/Cache]
    F --> G[Business Logic]
    G --> H[Return Response]
    H --> I[Observability<br/>Logging/Metrics]
    I --> J[Client Response]
```

## Folder Responsibilities

```mermaid
graph TD
    subgraph "LegalAI Monorepo"
        subgraph "Backend Services"
            SV[services/] --> API[api-gateway<br/>Routing, Rate Limiting]
            SV --> AUTH[auth-service<br/>JWT, OAuth, RBAC]
            SV --> AI[ai-orchestrator<br/>RAG Pipeline]
            SV --> SEARCH[search-service<br/>Hybrid Search]
            SV --> EMBED[embedding-service<br/>Text Embeddings]
            SV --> CRAWL[crawler-service<br/>Web Crawling]
            SV --> META[metadata-service<br/>Metadata CRUD]
            SV --> DOC[document-service<br/>Document CRUD]
            SV --> OBS[observability-service<br/>Health, Metrics]
        end

        subgraph "Processing & Orchestration"
            SPARK[spark/] --> JOBS[ETL Jobs<br/>OCR, Chunking]
            SPARK --> PROC[Processors<br/>Text Processing]
            AIR[airflow/] --> DAGS[DAG Definitions<br/>Workflows]
        end

        subgraph "Shared & Infrastructure"
            SHARED[shared/] --> LIB[Shared Libraries]
            DOCKER[docker/] --> IMGS[Docker Images]
            HELM[helm/] --> K8S[Kubernetes Manifests]
            INFRA[infra/] --> TF[Terraform]
            SCRIPTS[scripts/] --> TOOLS[Dev Tools]
        end

        subgraph "Frontend & Tests"
            FE[frontend/] --> APP[Next.js App]
            FE --> COMP[Components]
            TESTS[tests/] --> INT[Integration Tests]
        end
    end
```

## Service Dependencies

```mermaid
graph LR
    subgraph "Dependencies"
        direction TB
        GW[API Gateway] --> AUTH[Auth Service<br/>JWT validation]
        GW --> AI[AI Orchestrator<br/>Chat]
        GW --> SEARCH[Search Service<br/>Queries]
        GW --> DOC[Document Service<br/>Document mgmt]
        GW --> OBS[Observability<br/>Monitoring]

        AI --> EMBED[Embedding Service<br/>get embedding]
        AI --> SEARCH

        EMBED --> QDRANT[Qdrant<br/>store embeddings]
        EMBED --> REDIS[Redis<br/>caching]

        SEARCH --> QDRANT[Qdrant<br/>vector search]
        SEARCH --> REDIS[Redis<br/>result caching]

        CRAWL --> MINIO[MinIO<br/>store documents]
        CRAWL --> REDIS[Redis<br/>queue]

        META --> PG[PostgreSQL<br/>metadata]
        META --> REDIS
    end
```

## Key Design Patterns

1. **Microservices**: Each service is independently deployable
2. **RAG (Retrieval-Augmented Generation)**: AI responses grounded in document context
3. **Event-Driven**: Ingestion pipeline triggered by document events
4. **CQRS (Command Query Responsibility Segregation)**: Separate read/write paths for document operations
5. **Health Checks**: All services expose `/health` endpoint
6. **Configuration**: pydantic-settings with environment variables
7. **Async I/O**: All services use async/await