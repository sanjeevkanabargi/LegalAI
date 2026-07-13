# Context Loading Guide

This guide describes which files should be loaded for common tasks. Load only what's needed - never scan the entire repository.

## Task: Adding an API Endpoint

1. `.ai/README.md` - Understand project structure
2. `.ai/api.md` - See existing endpoint patterns
3. `.ai/modules/{service-name}.md` - Understand service architecture
4. Copy endpoint pattern from similar service

**Files to load**: ~4-5 files maximum

## Task: Bug Fixing

1. `.ai/README.md` - Project context
2. Error message or endpoint involved
3. `.ai/modules/{service-name}.md` - Service context
4. Service source file with the bug

## Task: Frontend Change

1. `.ai/README.md` - Understand project
2. `.ai/modules/frontend.md` - Frontend structure
3. `.ai/api.md` - Relevant API endpoints
4. Specific component or page file

## Task: Database Migration

1. `.ai/database.md` - Current schema
2. `.ai/modules/auth-service.md` - Alembic setup
3. Migration file location: `services/auth-service/alembic/versions/`

## Task: Performance Optimization

1. `.ai/architecture.md` - System flow
2. `.ai/modules/{service-name}.md` - Service details
3. `.ai/dependencies.md` - Library versions
4. Service source files for bottlenecks

## Task: Authentication

1. `.ai/architecture.md` - Auth flow
2. `.ai/coding-style.md` - Code standards
3. `.ai/modules/auth-service.md` - Auth implementation
4. `.ai/api.md` - Auth endpoints

## Task: Search

1. `.ai/architecture.md` - Data flow
2. `.ai/modules/search-service.md` - Search implementation
3. `.ai/modules/embedding-service.md` - Embeddings for search

## Task: Deployment

1. `.ai/deployment.md` - Deployment guide
2. `docker-compose.yml` - Service configuration
3. `.env.example` - Environment variables

## Task: CI/CD

1. `.github/workflows/` directory (only if needed)
2. `.ai/deployment.md` - Release process

## Task: Testing

1. `.ai/testing.md` - Testing patterns
2. `.ai/coding-style.md` - Code standards
3. `tests/` directory structure (specific files only)

## Task: Documentation

1. `.ai/README.md` - Current docs structure
2. Relevant module/service documentation
3. Source files for accuracy

## Token Efficiency Target

A well-prepared AI agent should be able to understand 95% of the project by loading:
- `.ai/README.md` (this knowledge base entry point)
- Plus 1-2 module documentation files

**Total token target**: < 50K tokens (~15-20% of context)