# LegalAI System Architecture

## Overview

This document describes the LegalAI system architecture, designed for processing legal documents and providing AI-powered capabilities to lawyers.

## Architecture Diagram

```
                              Internet
                                  │
                     ┌────────────┴────────────┐
                     │                         │
                PDF Crawler              HTML Crawler
                     │                         │
                     └────────────┬────────────┘
                                  │
                           Object Storage
                        (Local/GCS Compatible)
                                  │
                     Metadata & Processing Queue
                                  │
                           Airflow Scheduler
                                  │
                           Spark ETL Service
                                  │
                  ┌───────────────┴────────────────┐
                  │                                │
          PostgreSQL Metadata              Embedding Service
                  │                                │
                  └───────────────┬────────────────┘
                                  │
                              Qdrant
                                  │
                         AI Orchestrator
                                  │
                 ┌────────────────┼────────────────┐
                 │                │                │
          Gemini API        Ollama        Future Claude/OpenAI
                                  │
                             API Gateway
                                  │
                        Authentication Service
                                  │
                             Frontend (NextJS)
                                  │
                               Lawyers
```

## Component Analysis

### Data Ingestion Layer

#### **PDF Crawler**
- Responsible for crawling and extracting PDF documents
- Handles PDF parsing and metadata extraction
- Feeds data into Object Storage

#### **HTML Crawler**
- Responsible for crawling and extracting HTML content
- Handles web scraping of legal resources
- Feeds data into Object Storage alongside PDF Crawler

### Storage Layer

#### **Object Storage (Local/GCS Compatible)**
- Primary storage for crawled documents
- Compatible with Google Cloud Storage APIs
- Can run locally for development/testing
- Stores both PDF and HTML content

#### **Metadata & Processing Queue**
- Stores document metadata
- Acts as a queue for processing tasks
- Manages document lifecycle and state

### Processing Layer

#### **Airflow Scheduler**
- Orchestrates ETL workflows
- Schedules and monitors data processing tasks
- Manages dependencies between processing steps

#### **Spark ETL Service**
- Performs large-scale data processing
- Extracts, transforms, and loads document data
- Processes data for AI model consumption

### Data Management Layer

#### **PostgreSQL Metadata**
- Stores structured metadata about documents
- Maintains indexing and search configurations
- Provides relational data capabilities

#### **Embedding Service**
- Generates vector embeddings from processed text
- Converts legal documents into numerical representations
- Prepares data for similarity search

#### **Qdrant**
- Vector database for storing embeddings
- Enables similarity search and retrieval
- Optimized for high-dimensional vector data

### AI Orchestration Layer

#### **AI Orchestrator**
- Central coordination point for AI operations
- Routes requests to appropriate AI services
- Manages AI model selection and fallback logic

#### **Gemini API**
- Google's AI service integration
- Primary AI model for legal analysis
- Provides advanced reasoning capabilities

#### **Ollama**
- Local AI model serving platform
- Provides on-premises AI capabilities
- Alternative/fallback to cloud AI services

#### **Future Claude/OpenAI**
- Placeholder for future AI service integrations
- Planned extensibility for additional models
- Allows A/B testing and model comparison

### API & Client Layer

#### **API Gateway**
- Unified entry point for all API requests
- Handles routing, rate limiting, and request/response transformation
- Provides RESTful interface to downstream services

#### **Authentication Service**
- Manages user authentication and authorization
- Handles session management and token validation
- Ensures secure access to legal documents

#### **Frontend (NextJS)**
- User interface for lawyers and legal professionals
- Built with NextJS framework
- Provides case management, search, and AI interaction capabilities

## Key Architectural Patterns

### Scalability Considerations
- **Hybrid Storage**: Object storage can scale horizontally across local and cloud environments
- **Multi-Model AI**: Supports multiple AI providers for redundancy and performance
- **Queue-Based Processing**: Asynchronous processing allows for horizontal scaling

### Data Flow
1. Documents are crawled from Internet (PDF/HTML)
2. Raw content stored in Object Storage
3. Metadata extracted and queued for processing
4. Airflow orchestrates ETL workflows via Spark
5. Processed text sent to Embedding Service
6. Embeddings stored in Qdrant vector database
7. AI Orchestrator coordinates model inference
8. API Gateway exposes functionality to authenticated users
9. Frontend provides user interface to lawyers

### Extensibility Points
- **New Crawler Types**: Easy to add new document sources
- **AI Model Providers**: Pluggable architecture for AI services
- **Authentication Methods**: Support for multiple auth strategies
- **Storage Backends**: Compatible with multiple cloud providers

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Crawling | Custom PDF/HTML Crawlers | Document ingestion |
| Storage | Local/GCS Compatible Object Storage | Document persistence |
| Orchestration | Apache Airflow | Workflow scheduling |
| Processing | Apache Spark | ETL operations |
| Database | PostgreSQL | Metadata storage |
| Embeddings | Embedding Service | Vector generation |
| Vector DB | Qdrant | Similarity search |
| AI Services | Gemini, Ollama, (Future: Claude/OpenAI) | AI inference |
| API | API Gateway | Request routing |
| Auth | Authentication Service | Security |
| Frontend | NextJS | User interface |

---

## Project Directory Structure

```
legal-ai/
├── services/
│   ├── api-gateway/
│   ├── auth-service/
│   ├── ai-orchestrator/
│   ├── crawler-service/
│   ├── ingestion-service/
│   ├── embedding-service/
│   ├── metadata-service/
│   ├── search-service/
│   ├── document-service/
│   └── observability-service/
├── frontend/
├── spark/
├── airflow/
├── shared/
├── docker/
├── helm/
├── infra/
├── docs/
├── scripts/
└── tests/
```

### Directory Purpose Mapping

| Directory | Purpose |
|-----------|---------|
| `services/` | Contains all backend microservices |
| `frontend/` | NextJS frontend application |
| `spark/` | Spark ETL job definitions and configurations |
| `airflow/` | Airflow DAG definitions and orchestration logic |
| `shared/` | Shared libraries and common utilities |
| `docker/` | Docker configurations and compose files |
| `helm/` | Kubernetes Helm charts for deployment |
| `infra/` | Infrastructure as code (Terraform, etc.) |
| `docs/` | Additional documentation |
| `scripts/` | Utility scripts for development/ops |
| `tests/` | Test suites for all components |

### Service Mapping to Architecture Components

| Service | Architecture Component | Purpose |
|---------|----------------------|---------|
| `crawler-service/` | PDF Crawler + HTML Crawler | Document ingestion from web sources |
| `ingestion-service/` | Object Storage integration | Initial document storage handling |
| `metadata-service/` | Metadata & Processing Queue + PostgreSQL | Metadata management and storage |
| `embedding-service/` | Embedding Service | Vector embedding generation |
| `search-service/` | Qdrant integration | Vector similarity search |
| `ai-orchestrator/` | AI Orchestrator | AI model routing and coordination |
| `api-gateway/` | API Gateway | External API exposure |
| `auth-service/` | Authentication Service | User authentication/authorization |
| `document-service/` | Document management | Document CRUD operations |
| `observability-service/` | Monitoring/Logging | System observability |

---

## Runtime Request Flow (Frontend Perspective)

The following diagram shows the request flow when lawyers interact with the system through the frontend:

```
Frontend
    │
    ▼
API Gateway
    │
┌────┼────┐
│    │    │
▼    ▼    ▼

Auth

Search

Documents

    │
    ▼

AI Orchestrator
    │

Retriever
    │

Embedding Service
    │

Qdrant
```

### Request Flow Explanation

1. **Frontend** - Lawyers interact through the NextJS UI
2. **API Gateway** - All requests are routed through the gateway
3. **Auth Service** - Validates user credentials and permissions
4. **Search/Documents** - Handle specific query and document operations
5. **AI Orchestrator** - Coordinates AI model selection for legal analysis
6. **Retriever** - Retrieves relevant context from vector store
7. **Embedding Service** - Converts queries to vector representations
8. **Qdrant** - Stores and retrieves document embeddings

---

*Document created: 2026-08-07*
