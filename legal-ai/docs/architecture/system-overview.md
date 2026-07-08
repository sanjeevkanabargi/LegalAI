# System Overview

This document provides a detailed overview of the LegalAI system architecture.

## High-Level Architecture

LegalAI is designed as a microservices architecture with the following key components:

### Data Flow Architecture

```
┌──────────┐     ┌─────────┐     ┌──────────────┐     ┌──────────────┐
│ Internet │────▶│ Crawler │────▶│ Object Store │────▶│ Processing   │
└──────────┘     └─────────┘     └──────────────┘     └──────────────┘
                                                              │
                                                              ▼
┌──────────┐     ┌─────────┐     ┌──────────────┐     ┌──────────────┐
│ Lawyers  │◀───│ API     │◀───│ AI           │◀───│ Vector DB    │
│ (Frontend)    │ Gateway │     │ Orchestrator │     │ (Qdrant)     │
└──────────┘     └─────────┘     └──────────────┘     └──────────────┘
                      ▲
                      │
              ┌───────┴───────┐
              │               │
       ┌──────────┐     ┌──────────┐
       │ Auth     │     │ Search   │
       │ Service  │     │ Service  │
       └──────────┘     └──────────┘
```

## Services

### API Gateway (`services/api-gateway`)
- Single entry point for all external API calls
- Request routing and aggregation
- Rate limiting and authentication

### Authentication Service (`services/auth-service`)
- User authentication and authorization
- JWT token management
- Session handling

### AI Orchestrator (`services/ai-orchestrator`)
- AI model routing and selection
- Request/response handling
- Integration with Gemini, Ollama, and future providers

### Search Service (`services/search-service`)
- Vector similarity search
- Query processing
- Result ranking

### Embedding Service (`services/embedding-service`)
- Text embedding generation
- Batch processing
- Model management

### Crawler Service (`services/crawler-service`)
- PDF and HTML document crawling
- Content extraction
- Initial storage handling

### Metadata Service (`services/metadata-service`)
- Document metadata management
- Database operations
- Search indexing

### Document Service (`services/document-service`)
- Document CRUD operations
- Version management
- Access control

### Observability Service (`services/observability-service`)
- Logging aggregation
- Metrics collection
- Health monitoring