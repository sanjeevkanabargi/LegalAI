.PHONY: help install dev build test lint format clean docker-up docker-down docker-logs docker-clean

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install all dependencies
	pnpm install
	pip install -r requirements.txt 2>/dev/null || true

dev: ## Start development environment
	docker-compose up -d
	pnpm run dev

build: ## Build all services
	pnpm run build

test: ## Run all tests
	pnpm run test

lint: ## Run all linters
	pnpm run lint
	ruff check .
	mypy services/ shared/

format: ## Format all code
	pnpm run format
	ruff format .
	black .

clean: ## Clean build artifacts and cache
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true

# Docker commands
docker-up: ## Start Docker containers
	docker-compose up -d

docker-down: ## Stop Docker containers
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-clean: ## Clean Docker volumes and containers
	docker-compose down -v --rmi local

# Database commands
db-migrate: ## Run database migrations
	cd services/metadata-service && alembic upgrade head

db-reset: ## Reset database
	docker-compose down -v postgres
	docker-compose up -d postgres

# Python tools
pip-tools: ## Install Python development tools
	pip install ruff black mypy pre-commit

pre-commit-install: ## Install pre-commit hooks
	pre-commit install

pre-commit-run: ## Run pre-commit on all files
	pre-commit run --all-files