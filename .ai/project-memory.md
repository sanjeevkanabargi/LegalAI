# Project Memory

## Architectural Decisions

### 1. Microservices Architecture
- **Decision**: Split into 8+ microservices
- **Rationale**: Independent scaling, clear ownership, technology flexibility
- **Tradeoff**: Increased complexity in service coordination

### 2. Qdrant for Vector Storage
- **Decision**: Use Qdrant instead of Pinecone/Weaviate
- **Rationale**: Self-hosted, open-source, good performance
- **Tradeoff**: More ops overhead than managed solution

### 3. FastAPI for Backend
- **Decision**: Python + FastAPI framework
- **Rationale**: Async support, Pydantic integration, OpenAPI docs
- **Tradeoff**: Slower than Go/Node for some workloads

### 4. Next.js 14+ App Router
- **Decision**: Use App Router (not Pages Router)
- **Rationale**: New features, better performance, streaming
- **Tradeoff**: New patterns to learn

## Known Technical Debt

### 1. Embedding Service Spark Import Issue
- **Location**: `services/embedding-service/app/core/__init__.py`
- **Issue**: Imports from `spark.embedding.providers` which doesn't exist
- **Impact**: Embedding service fails to start
- **Fix Needed**: Remove spark import, use direct provider classes

### 2. Missing Configuration in Services
- **Location**: Some services may have incorrect settings attribute access
- **Issue**: `settings.service.version` access failing
- **Impact**: Service startup errors
- **Fix Needed**: Ensure proper pydantic-settings configuration

### 3. No Circuit Breaker Pattern
- **Location**: All services with external dependencies
- **Issue**: Cascading failures on service outages
- **Impact**: Poor resilience
- **Fix Needed**: Add circuit breaker (e.g., with tenacity or custom)

### 4. No Rate Limiting Implementation
- **Location**: API Gateway
- **Issue**: Rate limiting middleware exists but may not be fully functional
- **Fix Needed**: Implement Redis-backed rate limiting

## Current Roadmap

### Q3 2026 (Planned)
- [ ] Fix embedding service configuration
- [ ] Implement RBAC roles
- [ ] Add conversation history export
- [ ] Improve error handling with circuit breakers

### Future
- [ ] Multi-tenancy support
- [ ] Document versioning
- [ ] Advanced analytics dashboard
- [ ] Mobile app

## Design Tradeoffs

### Vector Dimensions
- **Choice**: 384 (all-MiniLM-L6-v2)
- **Alternative**: 768 (larger models)
- **Reason**: Faster inference, smaller storage

### Context Window
- **Choice**: 8192 tokens max
- **Alternative**: Model-specific limits
- **Reason**: Balance between context and performance

## Frequently Changed Files

| File | Reason for Changes |
|------|-------------------|
| `services/ai-orchestrator/app/main.py` | Chat logic updates |
| `services/search-service/app/main.py` | Search algorithm changes |
| `docker-compose.yml` | Service configuration |
| `.ai/modules/*.md` | Documentation updates |
| `frontend/app/chat/page.tsx` | UI improvements |

## Critical Modules

1. **AI Orchestrator** - Core business logic
2. **Search Service** - Primary user-facing functionality
3. **Embedding Service** - Required for all AI features
4. **Auth Service** - Security boundary
5. **Document Service** - Data persistence

## Assumptions Log

1. **Documents are legal cases** - Not general documents
2. **Single tenant** - No customer isolation needed yet
3. **Indian jurisdiction** - Based on project context
4. **Docker development** - Local setup assumes Docker
5. **Gemini primary** - Google AI is main LLM provider

## Open Questions

1. Should we add document versioning?
2. What are the performance requirements for search?
3. Do we need multi-region deployment support?
4. Should we support PDF annotation?
5. What audit requirements exist for legal documents?