# LegalAI Project Context

**Last Updated:** 2026-08-07

## Overview

LegalAI is a production-grade microservices monorepo for AI-powered legal document analysis and management. It processes legal documents through a sophisticated pipeline involving crawlers, storage, ETL processing, and AI services to provide capabilities to lawyers.

## Architecture Summary

```
Internet → Crawlers → Object Storage → Metadata Queue → Airflow/Spark → PostgreSQL/Qdrant
                                                            ↓
                                                    AI Orchestrator → Gemini/Ollama
                                                            ↓
                                                    API Gateway → Frontend → Lawyers
```

### How it works (step by step):
1. **Crawlers** find and download legal documents
2. **Airflow/Spark** process documents (extract text, create embeddings)
3. **Qdrant** stores embeddings for semantic search
4. **AI Orchestrator** answers your questions using LLMs
5. **Frontend** shows results to lawyers

## Architecture Layers

### 1. Data Ingestion Layer
- **PDF Crawler** - Downloads PDF documents
- **HTML Crawler** - Downloads web pages

### 2. Storage Layer
- **Object Storage (MinIO)** - Stores raw documents
- **PostgreSQL** - Stores document metadata and user data

### 3. Processing Layer
- **Airflow** - Schedules when to process documents
- **Spark** - Big data processing (text extraction, chunking)

### 4. Data Management Layer
- **Embedding Service** - Converts text to vectors
- **Qdrant** - Vector database for similarity search

### 5. AI Orchestration Layer
- **AI Orchestrator** - Coordinates AI responses
- **Gemini** - Google's AI (primary)
- **Ollama** - Local AI (fallback)

### 6. API & Client Layer
- **API Gateway** - Single entry point
- **Auth Service** - Handles login/signup
- **Frontend** - Web interface for lawyers

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Crawling | Custom PDF/HTML Crawlers | Find legal documents |
| Storage | MinIO | Store documents |
| Orchestration | Apache Airflow | Schedule work |
| Processing | Apache Spark | Process documents |
| Database | PostgreSQL | Store data |
| Embeddings | Embedding Service | Create vectors |
| Vector DB | Qdrant | Semantic search |
| Cache | Redis | Fast caching |
| AI Services | Gemini, Ollama | Answer questions |
| Observability | Prometheus, Grafana, Loki, Tempo | Monitoring |
| API | FastAPI | REST endpoints |
| Auth | FastAPI + JWT | Security |
| Frontend | NextJS | User interface |

## Services

| Service | Port | What it does |
|---------|------|--------------|
| api-gateway | 8000 | Routes all API requests |
| auth-service | 8001 | Handles user login/signup |
| ai-orchestrator | 8002 | Powers the chat feature |
| search-service | 8003 | Finds documents |
| embedding-service | 8004 | Converts text to vectors |
| observability-service | 8008 | Shows system health |

## Frontend Pages

| Page | Route | What you can do |
|------|-------|-----------------|
| Dashboard | /dashboard | See overview |
| Chat | /chat | Ask questions |
| Search | /search | Find documents |
| Documents | /documents | Upload documents |
| Observability | /observability | See system metrics |
| Settings | /settings | Configure APIs |
| Admin | /admin | Manage users |
| History | /history | Past conversations |

## Quick Start

```bash
# Install dependencies
make install

# Start development environment
make dev

# Run linting
make lint

# Run tests
make test
```

## For Junior Developers

Each service follows the same structure:
```
services/{service-name}/
├── app/
│   ├── main.py        # API routes
│   ├── core/          # Business logic
│   └── config/        # Settings
├── tests/             # Tests
└── README.md          # Documentation
```

Frontend follows:
```
frontend/
├── app/               # Pages
├── components/        # Reusable UI
└── lib/               # Utilities
```

See individual README files for service-specific details.