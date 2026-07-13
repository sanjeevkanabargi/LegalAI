# LegalAI Local Development Guide

This guide provides comprehensive instructions for running the LegalAI platform locally with a single command.

## Quick Start

```bash
# Clone the repository
git clone git@github.com:sanjeevkanabargi/LegalAI.git
cd LegalAI/legal-ai

# Make trigger.sh executable
chmod +x trigger.sh

# Run the entire platform
./trigger.sh
```

After execution, your browser will automatically open to the frontend at http://localhost:3000.

## Prerequisites

### Required Software

| Software | Minimum Version | Purpose |
|----------|----------------|---------|
| Python | 3.11+ | Backend services |
| Docker | 24.0+ | Containerization |
| Docker Compose | 2.0+ | Multi-container orchestration |
| Node.js | 18.0+ | Frontend development |
| npm | 9.0+ | Package management |
| pnpm | 8.0+ | Fast package manager (auto-installed) |

### Operating System Support

- **Linux** (Ubuntu/Debian, CentOS/RHEL, Fedora)
- **macOS** (12.0+)
- **Windows** (via WSL2)

## Architecture Overview

LegalAI is a microservices-based platform consisting of:

```
┌─────────────────────────────────────────────────────────────────┐
│                        LegalAI Platform                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │   Frontend  │    │ API Gateway │    │ Auth Service│         │
│  │   (NextJS)  │    │   (FastAPI) │    │   (FastAPI) │         │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘         │
│         │                  │                  │                 │
│         └──────────────────┼──────────────────┘                 │
│                            │                                    │
│         ┌──────────────────┼──────────────────┐                 │
│         ▼                  ▼                  ▼                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │AI Orchestrator│    │Search Service│    │Document Service│       │
│  │   (FastAPI)  │    │   (FastAPI)  │    │   (FastAPI)    │       │
│  └─────────────┘    └─────────────┘    └─────────────┘         │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                    Infrastructure Services                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐           │
│  │PostgreSQL│  │  Redis  │  │  Qdrant │  │  MinIO  │           │
│  │(Database)│  │ (Cache) │  │(Vectors)│  │(Storage) │           │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘           │
│                                                                  │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐           │
│  │  Spark  │  │ Airflow │  │Prometheus│  │ Grafana │           │
│  │(Compute)│  │(Workflow)│  │(Metrics) │  │(Dashboard)│         │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘           │
│                                                                  │
│  ┌─────────┐  ┌─────────┐                                        │
│  │  Loki   │  │  Tempo  │                                        │
│  │ (Logs)  │  │(Tracing)│                                        │
│  └─────────┘  └─────────┘                                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Folder Structure

```
legal-ai/
├── trigger.sh              # Main entry point
├── trigger.py              # Python entry point
├── .env.example            # Environment template
├── .env                    # Generated environment (auto-created)
├── docker-compose.yml      # Docker services definition
├── logs/                   # Log files
│   ├── startup.log
│   ├── install.log
│   └── errors.log
├── scripts/                # Utility scripts
│   ├── verify_environment.sh
│   ├── install_prerequisites.sh
│   ├── build_services.sh
│   ├── wait_for_services.sh
│   ├── health_check.sh
│   ├── cleanup.sh
│   ├── stop.sh
│   └── reset.sh
├── services/               # Backend microservices
│   ├── auth-service/
│   ├── api-gateway/
│   ├── ai-orchestrator/
│   ├── search-service/
│   ├── embedding-service/
│   ├── crawler-service/
│   ├── metadata-service/
│   ├── document-service/
│   └── observability-service/
├── frontend/               # NextJS frontend
├── docker/                 # Docker build files
├── spark/                  # Spark jobs and processors
├── airflow/                # Airflow DAGs
└── prometheus/             # Prometheus configuration
```

## How trigger.sh Works

The `trigger.sh` script executes the following steps:

### Step 1: Environment Verification
- Checks for required tools (Python, Docker, Node.js, etc.)
- Validates Docker daemon is running
- Detects operating system

### Step 2: Prerequisite Installation (if needed)
- Automatically installs missing packages on Linux/macOS
- Installs pnpm if not present
- Provides manual installation hints if auto-install fails

### Step 3: Environment Setup
- Creates `.env` file from `.env.example`
- Generates secure Fernet key for Airflow
- Creates Python virtual environment (`.venv`)
- Installs pnpm and frontend dependencies

### Step 4: Build Services
- Builds all Docker images
- Prepares shared Python package

### Step 5: Start Services
- Starts Docker Compose
- All services run in containers with proper networking

### Step 6: Wait for Services
- Waits for each service to become healthy
- Runs database migrations
- Initializes Qdrant collections
- Creates MinIO buckets

### Step 7: Health Checks
- Verifies all endpoints are responding
- Shows service summary

### Step 8: Open Browser
- Automatically opens http://localhost:3000

## Service Ports

| Service | Port | URL |
|---------|------|-----|
| Frontend | 3000 | http://localhost:3000 |
| API Gateway | 8000 | http://localhost:8000 |
| Auth Service | 8001 | http://localhost:8001 |
| AI Orchestrator | 8002 | http://localhost:8002 |
| Search Service | 8003 | http://localhost:8003 |
| Embedding Service | 8004 | http://localhost:8004 |
| Crawler Service | 8005 | http://localhost:8005 |
| Metadata Service | 8006 | http://localhost:8006 |
| Document Service | 8007 | http://localhost:8007 |
| Observability Service | 8008 | http://localhost:8008 |
| PostgreSQL | 5432 | postgresql://localhost:5432 |
| Redis | 6379 | redis://localhost:6379 |
| Qdrant | 6333 | http://localhost:6333 |
| MinIO API | 9000 | http://localhost:9000 |
| MinIO Console | 9001 | http://localhost:9001 |
| Grafana | 3001 | http://localhost:3001 |
| Prometheus | 9090 | http://localhost:9090 |
| Loki | 3100 | http://localhost:3100 |
| Tempo | 3200 | http://localhost:3200 |
| Spark Master UI | 8080 | http://localhost:8080 |
| Spark Web UI | 4040 | http://localhost:4040 |
| Airflow | 8081 | http://localhost:8081 |

## Default Credentials

| Service | Username | Password |
|---------|----------|----------|
| PostgreSQL | legalai | legalai |
| Redis | - | - |
| MinIO | minioadmin | minioadmin |
| Grafana | admin | admin |
| Airflow | airflow | airflow |

## Managing Services

### Stop All Services

```bash
./scripts/stop.sh
# or
docker compose down
```

### Reset Everything (Clean Start)

```bash
./scripts/reset.sh
```

This will:
- Stop and remove all containers
- Remove all volumes (database data will be lost)
- Remove generated `.env` file
- Remove Python virtual environment
- Remove Node.js modules

### Clean Up Docker Resources

```bash
./scripts/cleanup.sh
```

This removes:
- Dangling Docker images
- Unused volumes and networks
- Build cache

## Individual Scripts

| Script | Description |
|--------|-------------|
| `verify_environment.sh` | Check system prerequisites |
| `install_prerequisites.sh` | Install missing packages |
| `build_services.sh` | Build Docker images |
| `wait_for_services.sh` | Wait for services to be healthy |
| `health_check.sh` | Verify all endpoints |
| `stop.sh` | Stop all services |
| `reset.sh` | Complete cleanup and reset |
| `cleanup.sh` | Clean Docker resources |

## Troubleshooting

### Docker Issues

**Problem: Docker daemon not running**
```bash
# macOS
open -a Docker

# Linux
sudo systemctl start docker
```

**Problem: Permission denied for Docker**
```bash
# Add your user to the docker group
sudo usermod -aG docker $USER
# Log out and back in
```

### Port Conflicts

**Problem: Port already in use**

Check what's using the port:
```bash
# macOS
lsof -i :<port>

# Linux
sudo netstat -tulpn | grep <port>
# or
ss -tulpn | grep <port>
```

### Out of Disk Space

**Problem: Docker build fails due to disk space**
```bash
./scripts/cleanup.sh
# or manually
docker system prune -a
```

### Out of Memory

**Problem: Services crash due to memory constraints**

LegalAI requires at least 8GB RAM. For lower memory systems:
- Stop unnecessary services
- Increase Docker memory limit
- Use swap if needed

### Build Failures

**Problem: Docker image build fails**
```bash
# Check Docker logs
docker compose logs

# Rebuild specific service
docker compose build --no-cache <service-name>

# Clean and rebuild
./scripts/reset.sh
./trigger.sh
```

### Database Migration Issues

**Problem: Alembic migration fails**

The database is automatically initialized by Docker Compose. If you have issues:
```bash
# Check if PostgreSQL is ready
docker exec legal-ai-postgres pg_isready

# Manually run migrations
docker exec legal-ai-auth-service alembic upgrade head
```

### Frontend Not Loading

**Problem: Frontend shows loading spinner**

Check if the API gateway is accessible:
```bash
curl http://localhost:8000/health
```

The frontend requires backend services to function properly.

## FAQ

### Q: Do I need to run all services?

A: By default, `trigger.sh` starts all services. You can modify `docker-compose.yml` to disable services you don't need by adding `profiles: ["disabled"]` to services.

### Q: How do I add a new service?

A: 1. Add service configuration to `docker-compose.yml`
   2. Create a health check endpoint in your service
   3. Add wait logic in `wait_for_services.sh`

### Q: Can I run services without Docker?

A: Yes, but you'll need to set up each service manually. The Docker approach ensures all dependencies are properly isolated.

### Q: How do I update API keys?

A: Edit the `.env` file and add your keys:
```bash
GEMINI_API_KEY=your_key_here
OLLAMA_API_KEY=your_key_here
```

Then restart services:
```bash
docker compose down && docker compose up -d
```

### Q: Where are logs stored?

A: Logs are in the `logs/` directory:
- `startup.log` - Main startup process
- `install.log` - Package installation logs
- `errors.log` - Error messages
- `cleanup.log` - Cleanup operation logs

### Q: How do I access the running containers?

A: Use Docker exec:
```bash
# Access a service container
docker exec -it legal-ai-auth-service bash

# View logs
docker logs -f legal-ai-postgres
```

### Q: How do I develop a specific service?

A: Each service has its own directory under `services/` with:
- `app/` - Source code
- `tests/` - Test files
- `requirements.txt` or `pyproject.toml` - Dependencies
- `Dockerfile` - For individual building

## Advanced Configuration

### Using External Services

To use external PostgreSQL instead of Docker:
```bash
# In .env
POSTGRES_HOST=your-postgres-host
POSTGRES_PORT=5432
```

And comment out the postgres service in `docker-compose.yml`.

### Development Mode

The frontend and services run in development mode by default with hot-reloading enabled.

### Production Mode

For production-like local setup, modify the Docker Compose profiles to use production targets.

## Support

If you encounter issues not covered here:

1. Check logs in `logs/errors.log`
2. Verify all prerequisites are installed: `./scripts/verify_environment.sh`
3. Try a clean reset: `./scripts/reset.sh` then `./trigger.sh`
4. Open an issue on GitHub with logs and error details