# AGENTS.md - Rules for AI Agents Working on LegalAI

## Core Rules

1. **Never scan the entire repository unless explicitly requested.** Use `.ai/` documentation as the primary source of truth.

2. **Always read `.ai/README.md` first.** This is your entry point for understanding the project.

3. **Load only documentation relevant to the current task.** Follow the context-loading guide.

4. **Load source files only when documentation is insufficient.** Prefer documentation over code scanning.

5. **Reuse existing services.** Never duplicate logic that exists in another service.

6. **Prefer composition over duplication.** Extend existing patterns rather than creating new ones.

7. **Preserve architecture.** Follow the established microservice patterns.

8. **Update `.ai` documentation whenever code changes.** Keep documentation synchronized.

9. **Explain architectural decisions before implementing major changes.** Discuss impact.

10. **Write tests for all new functionality.** Tests are required for PRs to be merged.

11. **Keep backward compatibility unless instructed otherwise.** Don't break existing contracts.

## Service Architecture Rules

### Structure
- All services follow the same structure (see `.ai/repository-map.md`)
- Each service must expose `/health` endpoint returning `{"status": "ok", "service": "<name>"}`
- Use pydantic-settings for configuration
- Use loguru for logging
- All I/O must be async

### Dependencies
- Don't add unnecessary dependencies
- Check `.ai/dependencies.md` before adding packages
- Prefer existing providers (Google, Ollama, Sentence Transformers)

## Code Quality Rules

1. **Type hints required** for all Python functions
2. **Pydantic models** for all request/response validation
3. **Run `make lint`** before submitting changes
4. **Run `make test`** to ensure tests pass
5. **Follow naming conventions** from `.ai/coding-style.md`

## Testing Rules

1. **Minimum 80% coverage** for new code
2. **Test files** go in `services/{service}/tests/`
3. **Integration tests** in `tests/integration/`
4. **Mock external services** in unit tests

## How to Make Changes

### Adding a New Endpoint
1. Read `.ai/api.md` for existing patterns
2. Update the appropriate module doc in `.ai/modules/`
3. Implement in the relevant service
4. Add tests
5. Update `.ai/api.md` with new endpoint

### Adding a New Service
1. Follow the structure in `.ai/repository-map.md`
2. Document in `.ai/modules/{new-service}.md`
3. Add to `.ai/architecture.md` diagrams
4. Update `.ai/repository-map.md`

### Database Changes
1. Read `.ai/database.md` first
2. Update via Alembic migrations (auth-service)
3. Update `.ai/database.md` with schema changes

### Configuration Changes
1. Read `.ai/configuration.md`
2. Update the appropriate settings.py
3. Update `.ai/configuration.md` with new variables

## Getting Help

If documentation is missing or unclear:
1. Check `.ai/modules/` for service-specific docs
2. Check existing code patterns
3. Ask the human for clarification