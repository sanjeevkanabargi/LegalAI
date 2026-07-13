# Testing

## Testing Framework

### Python
- **Framework**: pytest
- **Async**: pytest-asyncio
- **Mocking**: unittest.mock

### TypeScript
- **Framework**: Jest
- **Components**: React Testing Library
- **Hook async**: @testing-library/react-hooks

## Test Structure

```
services/{service}/tests/
├── test_main.py          # Endpoint tests
├── test_core.py          # Core logic tests
└── conftest.py           # Fixtures

tests/
├── integration/          # Cross-service tests
└── performance/          # Load tests
```

## Running Tests

```bash
# All tests
make test

# Specific service
cd services/ai-orchestrator
pytest

# With coverage
pytest --cov=app

# Frontend tests
cd frontend
pnpm test
```

## Fixtures

### Python Fixtures
- `client` - FastAPI test client
- `mock_redis` - Mocked Redis
- `mock_qdrant` - Mocked Qdrant

### TypeScript Fixtures
- Mock API responses
- Render with providers

## Integration Tests

Located in `tests/integration/`. Test complete workflows:
- Document ingestion to query
- Authentication flow
- RAG pipeline

## Performance Tests

- `tests/performance/load_test.py` - API load testing
- Use locust or similar

## Coverage Expectations

- New code: 80%+ coverage required
- Core logic: 90%+ coverage
- Endpoints: 70%+ coverage

## Mocking

- External APIs: Mock in unit tests
- Databases: Use test containers or mocks