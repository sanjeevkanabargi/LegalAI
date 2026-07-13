# LegalAI AI Knowledge Base

Welcome! This is the canonical documentation source for LegalAI. Read this first before working on any codebase changes.

## Project Summary

LegalAI is a production-grade microservices monorepo for AI-powered legal document analysis and management. It processes legal documents through a sophisticated pipeline involving crawlers, storage, ETL processing, and AI services to provide capabilities to lawyers.

## Architecture Summary

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   Internet  │────▶│   Crawlers   │────▶│ Object Store │
└─────────────┘     └──────────────┘     └──────┬───────┘
                                                 │
                    ┌─────────────────────────────┘
                    ▼
┌────────────────────────────────────────────┐
│          Airflow/Spark Processing          │
│  (OCR, Chunking, Metadata Extraction)     │
└─────────────────────┬──────────────────────┘
                    │
                    ▼
┌─────────────┐     ┌──────────────┐
│ PostgreSQL  │     │   Qdrant     │
│ (Metadata)  │     │ (Vectors)    │
└──────┬──────┘     └──────┬───────┘
       │                   │
       └─────────┐─────────┘
                 ▼
┌─────────────────────────────────────────────┐
│            AI Orchestrator                  │
│  (RAG Pipeline: Retrieve → Generate)       │
│  Models: Gemini (primary), Ollama (fallback)│
└─────────────────────┬─────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────┐
│              API Gateway                    │
│         (Port 8000 - Entry Point)          │
└─────────────────────┬─────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────┐
│               Frontend                      │
│           (Next.js 14+ / Port 3000)        │
└─────────────────────────────────────────────┘
```

## Folder Map

| Folder | Purpose |
|--------|---------|
| `services/` | Backend microservices (8 FastAPI services) |
| `frontend/` | Next.js 14+ React frontend |
| `spark/` | Apache Spark ETL jobs and processors |
| `airflow/` | Apache Airflow DAG definitions |
| `shared/` | Shared Python libraries |
| `docker/` | Docker configurations |
| `helm/` | Kubernetes Helm charts |
| `infra/` | Terraform infrastructure |
| `scripts/` | Development/operations scripts |
| `tests/` | Test suites |

## Documentation Index

| Document | Description |
|----------|-------------|
| `architecture.md` | Overall system architecture |
| `repository-map.md` | Repository structure and folder ownership |
| `modules/` | Individual service documentation |
| `api.md` | REST API endpoints |
| `database.md` | Database schemas and models |
| `business-rules.md` | Business workflows and rules |
| `coding-style.md` | Coding standards and conventions |
| `dependencies.md` | Library dependencies |
| `deployment.md` | Docker, Kubernetes, and cloud deployment |
| `testing.md` | Testing framework and patterns |
| `configuration.md` | Environment variables |
| `glossary.md` | Project terminology |
| `context-loading.md` | Loading strategy for AI agents |
| `project-memory.md` | Architectural decisions and technical debt |

## Service Ports

| Service | Port | URL |
|---------|------|-----|
| Frontend | 3000 | http://localhost:3000 |
| API Gateway | 8000 | http://localhost:8000 |
| Auth Service | 8001 | http://localhost:8001 |
| AI Orchestrator | 8002 | http://localhost:8002 |
| Search Service | 8003 | http://localhost:8003 |
| Embedding Service | 8004 | http://localhost:8004 |
| Crawler Service | 8005 | http://localhost:8005 |
| Metadata Service | 8006 | http://localhost:8006 |
| Document Service | 8007 | http://localhost:8007 |
| Observability Service | 8008 | http://localhost:8008 |

## Recommended Reading Order

1. **Start here**: `.ai/README.md` (this file)
2. **For understanding workflow**: `.ai/architecture.md`
3. **For specific service changes**: `.ai/modules/<service-name>.md`
4. **For API changes**: `.ai/api.md`
5. **For database changes**: `.ai/database.md`

## Rules for AI Agents

1. Never scan the entire repository unless explicitly requested
2. Always read `.ai/README.md` first
3. Load only documentation relevant to the current task
4. Load source files only when documentation is insufficient
5. Update `.ai` documentation whenever code changes
6. Reuse existing services; never duplicate logic
7. Prefer composition over duplication
8. Write tests for all new functionality
9. Keep backward compatibility unless instructed otherwise

## Example Task Routing

| Task Type | Read These Files |
|-----------|-----------------|
| Authentication | `architecture.md` → `coding-style.md` → `modules/auth-service.md` → `api.md` |
| Search | `architecture.md` → `modules/search-service.md` → `database.md` |
| Chat/AI | `architecture.md` → `modules/ai-orchestrator.md` |
| Frontend UI | `modules/frontend.md` → `api.md` |
| Database Migration | `modules/auth-service.md` → `database.md` |
| Deployment | `deployment.md` |
| Testing | `testing.md` |