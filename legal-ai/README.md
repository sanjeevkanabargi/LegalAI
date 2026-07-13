# LegalAI

Production-grade microservices monorepo for AI-powered legal document analysis and management.

## What is LegalAI?

LegalAI helps lawyers and legal professionals analyze legal documents using artificial intelligence. You can ask questions about your documents and get answers backed by actual citations from the source material.

## Architecture Overview

LegalAI processes legal documents through a sophisticated pipeline:

```
Internet → Crawlers → Object Storage → Metadata Queue → Airflow/Spark → PostgreSQL/Qdrant
                                                         ↓
                                                   AI Orchestrator → Gemini/Ollama
                                                         ↓
                                                 API Gateway → Frontend → Lawyers
```

### Data Flow Explained:
1. **Crawlers** - Find and download legal documents from the internet
2. **Spark/Airflow** - Process documents (OCR, chunking, extracting metadata)
3. **Embedding Service** - Convert text to vectors for semantic search
4. **AI Orchestrator** - Answers your questions using LLMs
5. **Frontend** - User interface to interact with the system

## Quick Start

### Prerequisites
- **Node.js** (version 18 or higher) - For frontend
- **Python** (version 3.11 or higher) - For backend services
- **pnpm** (version 8 or higher) - Package manager for Node.js
- **Docker** and **Docker Compose** - For running databases
- **Make** - For running commands

### Quick Start with Docker (Recommended)

```bash
# From the project root (legal-ai/)
docker compose up -d

# Frontend will be available at http://localhost:3000
# API Gateway at http://localhost:8000
```

### Manual Installation

Alternatively, you can set up each component separately:

```bash
# Step 1: Install all dependencies
make install

# Step 2: Start the development environment
make dev

# Step 3: Run linting to check code quality
make lint

# Step 4: Run tests to verify everything works
make test
```

## Project Structure

```
legal-ai/
├── services/              # Backend microservices (Python/FastAPI)
│   ├── api-gateway/       # Single entry point for all APIs
│   ├── auth-service/      # User login, JWT tokens
│   ├── ai-orchestrator/   # AI model orchestration
│   ├── search-service/    # Find documents
│   ├── embedding-service/ # Convert text to vectors
│   ├── crawler-service/   # Download legal documents
│   ├── metadata-service/  # Store document metadata
│   ├── document-service/  # Create, read, update, delete documents
│   └── observability-service/ # Monitoring and logs
├── frontend/              # NextJS frontend application (React/TypeScript)
├── spark/                 # Spark ETL jobs for data processing
├── airflow/               # Airflow DAG definitions for workflows
├── shared/                # Shared code used by multiple services
├── docs/                  # Documentation
├── helm/                  # Kubernetes deployment files
├── infra/terraform/       # Cloud infrastructure setup
├── docker/                # Docker configurations
│   ├── frontend.Dockerfile    # Frontend Docker build (uses pnpm)
│   └── services.Dockerfile    # Backend services Docker build
└── tests/                 # Test suites
```

## Services

| Service | Description | Port | What You Need to Know |
|---------|-------------|------|----------------------|
| api-gateway | Unified API entry point | 8000 | All requests go through here first |
| auth-service | Authentication & authorization | 8001 | Handles login, signup, JWT tokens |
| ai-orchestrator | AI model routing and coordination | 8002 | Powers the chat feature |
| search-service | Vector similarity search | 8003 | Finds relevant documents |
| embedding-service | Text embedding generation | 8004 | Converts text to numbers for searching |
| crawler-service | Document crawling | - | Downloads legal documents |
| metadata-service | Metadata management | - | Stores document information |
| document-service | Document CRUD operations | - | Manages document storage |
| observability-service | Monitoring & logging | 8008 | Shows system health |

## Development Setup

### Step 1: Install Dependencies

```bash
# Install Node.js packages (frontend)
pnpm install

# Create Python virtual environment and install packages
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

### Step 2: Install Pre-commit Hooks

Pre-commit hooks automatically check your code before you commit:

```bash
make pre-commit-install
```

### Step 3: Start Infrastructure Services

```bash
# Start databases (PostgreSQL, Redis, Qdrant, etc.)
docker-compose up -d
```

### Step 4: Run Individual Services

```bash
# Each service can be run separately
cd services/auth-service
uvicorn app.main:app --reload --port 8001

# Or use the Makefile shortcuts
make run-auth
make run-ai
make run-search
```

## How Each Service Works

### Auth Service (8001)
**Purpose:** Handles user authentication
- Login with email/password
- Sign up with email/password
- Google OAuth login
- JWT token generation

### AI Orchestrator (8002)
**Purpose:** Powers the chat
- Receives questions from users
- Retrieves relevant documents
- Calls AI models (Gemini, Ollama)
- Generates citations for sources
- Streams responses in real-time

### Search Service (8003)
**Purpose:** Finds documents
- Hybrid search (text + semantic)
- Search by case name, judge, section
- Pagination and filtering

### Embedding Service (8004)
**Purpose:** Converts text to vectors
- Uses Google, Ollama, or local models
- Batch processing for efficiency
- Stores vectors in Qdrant

## Documentation

- [Architecture](ARCHITECTURE.md) - High-level architecture
- [Contributing](CONTRIBUTING.md) - How to contribute
- [docs/](docs/) - Additional documentation
- [Frontend README](frontend/README.md) - Frontend development guide

## License

MIT License - see [LICENSE](../LICENSE) for details.