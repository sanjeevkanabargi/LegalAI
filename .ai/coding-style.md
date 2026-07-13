# Coding Standards

## Formatting

### Python
- **Formatter**: ruff (configured in `ruff.toml`)
- **Line Length**: 88 characters
- **Indentation**: 4 spaces
- **Quotes**: Double quotes preferred

### TypeScript
- **Formatter**: Prettier
- **Linter**: ESLint
- **Indentation**: 2 spaces

## Naming Conventions

### Python
| Type | Convention | Example |
|------|------------|---------|
| Variables | snake_case | `user_id`, `max_tokens` |
| Functions | snake_case | `get_user()`, `fetch_documents()` |
| Classes | PascalCase | `UserService`, `DocumentModel` |
| Constants | UPPER_SNAKE_CASE | `MAX_TOKENS`, `DEFAULT_LIMIT` |
| Private | _prefix | `_internal_method()` |

### TypeScript
| Type | Convention | Example |
|------|------------|---------|
| Variables | camelCase | `userId`, `maxTokens` |
| Functions | camelCase | `getUser()`, `fetchDocuments()` |
| Components | PascalCase | `UserCard`, `DocumentList` |
| Files | kebab-case | `user-card.tsx`, `api-client.ts` |
| Constants | UPPER_SNAKE_CASE | `MAX_TOKENS` |

## Architecture Principles

1. **Microservices**: Each service owns its domain
2. **Async I/O**: All I/O operations use async/await
3. **Type Hints**: Required for Python functions
4. **Pydantic Models**: All request/response validation
5. **Configuration**: pydantic-settings with environment variables
6. **Logging**: loguru for structured logging
7. **Health Checks**: All services must expose `/health`

## Design Patterns

### Service Structure
```
services/{service}/
├── app/main.py         # Entry point
├── app/core/           # Business logic
│   └── *.py           # Feature modules
└── app/config/         # Settings
    └── settings.py
```

### Repository Pattern
Services access data through repository-like functions in `core/` modules.

### Dependency Injection
Configuration is injected via pydantic-settings, not hardcoded.

## Logging

Use loguru for structured logging:

```python
from loguru import logger

logger.info(f"Processing query: {query}")
logger.error(f"Failed to connect: {error}")
```

## Error Handling

```python
# HTTP Exceptions
from fastapi import HTTPException

raise HTTPException(status_code=404, detail="Document not found")

# Service errors
try:
    result = await operation()
except Exception as e:
    logger.error(f"Operation failed: {e}")
    raise HTTPException(status_code=500, detail="Internal error")
```

## Testing Expectations

- All new functionality must have tests
- Use pytest for Python
- Use Jest + React Testing Library for TypeScript
- Tests in `tests/` directory alongside service

## Performance Guidelines

1. **Async Everywhere**: Use async I/O for all service calls
2. **Connection Pooling**: Reuse HTTP clients
3. **Caching**: Use Redis for expensive operations
4. **Pagination**: Always paginate list endpoints

## Security Guidelines

1. **Never log secrets**: Don't log API keys, passwords
2. **Validate input**: Always validate with Pydantic
3. **Use HTTPS**: Production must use TLS
4. **Rate limiting**: Implement at API gateway
5. **JWT validation**: All protected endpoints

## Code Review Expectations

- Tests must pass
- Linting must pass (`make lint`)
- Type checking must pass
- Documentation updated if needed