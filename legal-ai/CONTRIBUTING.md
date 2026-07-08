# Contributing to LegalAI

Thank you for your interest in contributing to LegalAI! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful, inclusive, and constructive in all interactions.

## Development Setup

### Prerequisites

- Node.js 18+
- Python 3.11+
- pnpm 8+
- Docker & Docker Compose
- Make

### Installation

```bash
# Clone the repository
git clone https://github.com/sanjeevkanabargi/LegalAI.git
cd LegalAI/legal-ai

# Install dependencies
make install

# Install pre-commit hooks
make pre-commit-install
```

## Project Structure

```
legal-ai/
├── services/        # Python microservices (FastAPI)
├── frontend/        # NextJS frontend
├── shared/          # Shared utilities
├── docker/         # Docker configurations
├── helm/           # Kubernetes Helm charts
└── infra/terraform/ # Infrastructure as code
```

## Coding Standards

### Python

- Use **Ruff** for linting
- Use **Black** for formatting
- Use **MyPy** for type checking
- Follow PEP 8 guidelines

### TypeScript/JavaScript

- Use **ESLint** for linting
- Use **Prettier** for formatting
- Prefer explicit types with TypeScript

### Git Hooks

Pre-commit hooks run automatically on commit. They check:
- Trailing whitespace
- YAML/JSON validity
- Code formatting
- Linting rules

## Branching Strategy

- `main` - Production-ready code
- `develop` - Main development branch
- Feature branches - `feature/feature-name`
- Hotfix branches - `hotfix/issue-name`

## Pull Request Process

1. Fork the repository
2. Create a feature branch from `develop`
3. Make changes with clear, atomic commits
4. Run tests and linting
5. Submit PR to `develop` branch
6. Code review required before merging

## Testing

```bash
# Run all tests
make test

# Run Python tests with coverage
pytest --cov=services --cov=shared
```

## Documentation

- Update relevant documentation in `docs/`
- Add ADRs for architectural decisions in `adr/`
- Include inline code comments where appropriate

## Questions?

Open an issue with the `question` label for help.