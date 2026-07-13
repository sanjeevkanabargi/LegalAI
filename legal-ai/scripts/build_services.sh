#!/usr/bin/env bash
# =============================================================================
# LegalAI Services Build Script
# =============================================================================
# This script builds all Docker images and prepares the environment.
# =============================================================================

set -Eeuo pipefail

# Colors for output
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly CYAN='\033[0;36m'
readonly NC='\033[0m'
readonly BOLD='\033[1m'

# Log files
readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
readonly LOG_DIR="${PROJECT_ROOT}/logs"
readonly STARTUP_LOG="${LOG_DIR}/startup.log"
readonly ERROR_LOG="${LOG_DIR}/errors.log"

# =============================================================================
# Utility Functions
# =============================================================================

log_info() {
    echo -e "${CYAN}[INFO]${NC} $1"
    echo "[INFO] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
    echo "[SUCCESS] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
    echo "[WARNING] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    echo "[ERROR] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${ERROR_LOG:-/tmp/errors.log}"
}

print_section() {
    echo ""
    echo -e "${BOLD}${BLUE}=========================================${NC}"
    echo -e "${BOLD}${BLUE}$1${NC}"
    echo -e "${BOLD}${BLUE}=========================================${NC}"
}

# =============================================================================
# Environment Setup Functions
# =============================================================================

generate_secrets() {
    print_section "Generating Secure Secrets"
    
    local env_file="${PROJECT_ROOT}/.env"
    local env_example="${PROJECT_ROOT}/.env.example"
    
    # Generate a secure Fernet key for Airflow
    local fernet_key
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        fernet_key=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())" 2>/dev/null || \
                    openssl rand -base64 44 | tr -d '/+' | head -c 44)
    else
        # Linux
        fernet_key=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())" 2>/dev/null || \
                    openssl rand -base64 44 | tr -d '/+' | head -c 44)
    fi
    
    log_success "Generated Airflow Fernet key"
    
    # Create .env from .env.example if needed
    if [[ ! -f "$env_file" ]] && [[ -f "$env_example" ]]; then
        log_info "Creating .env file from .env.example..."
        cp "$env_example" "$env_file"
        
        # Replace empty AIRFLOW_FERNET_KEY
        if [[ -n "$fernet_key" ]]; then
            sed -i.bak "s/^AIRFLOW_FERNET_KEY=.*$/AIRFLOW_FERNET_KEY=${fernet_key}/" "$env_file"
            rm -f "${env_file}.bak"
        fi
        
        log_success "Created .env file with secure secrets"
    elif [[ -f "$env_file" ]]; then
        log_info ".env file already exists, skipping creation"
    else
        log_warning ".env.example not found, creating minimal .env..."
        cat > "$env_file" << EOF
# Database
POSTGRES_USER=legalai
POSTGRES_PASSWORD=legalai
POSTGRES_DB=legalai
POSTGRES_PORT=5432

# MinIO
MINIO_USER=minioadmin
MINIO_PASSWORD=minioadmin

# Airflow
AIRFLOW_FERNET_KEY=${fernet_key}
AIRFLOW_USER=airflow
AIRFLOW_PASSWORD=airflow

# Grafana
GRAFANA_USER=admin
GRAFANA_PASSWORD=admin

# API Keys
GEMINI_API_KEY=
OLLAMA_API_KEY=
EOF
        log_success "Created minimal .env file"
    fi
}

setup_python_env() {
    print_section "Setting Up Python Environment"
    
    local venv_dir="${PROJECT_ROOT}/.venv"
    
    if [[ ! -d "$venv_dir" ]]; then
        log_info "Creating Python virtual environment..."
        python3 -m venv "$venv_dir"
        log_success "Created virtual environment at $venv_dir"
    else
        log_info "Virtual environment already exists at $venv_dir"
    fi
    
    # Activate and upgrade pip
    log_info "Upgrading pip..."
    "$venv_dir/bin/pip" install --upgrade pip || {
        log_warning "Failed to upgrade pip, continuing anyway"
    }
    
    # Install shared dependencies
    if [[ -f "${PROJECT_ROOT}/shared/pyproject.toml" ]]; then
        log_info "Installing shared package dependencies..."
        cd "${PROJECT_ROOT}/shared"
        "$venv_dir/bin/pip" install -e . --quiet || true
        cd "$PROJECT_ROOT"
    fi
    
    log_success "Python environment ready"
}

install_node_deps() {
    print_section "Installing Node.js Dependencies"
    
    cd "${PROJECT_ROOT}"
    
    # Check if pnpm is available, if not install it
    if ! command -v pnpm &> /dev/null; then
        log_info "Installing pnpm globally..."
        npm install -g pnpm || {
            log_error "Failed to install pnpm"
            return 1
        }
    fi
    
    # Install frontend dependencies
    if [[ -f "${PROJECT_ROOT}/frontend/package.json" ]]; then
        log_info "Installing frontend dependencies with pnpm..."
        (cd "${PROJECT_ROOT}/frontend" && pnpm install) || {
            log_error "Failed to install frontend dependencies"
            return 1
        }
        log_success "Installed frontend dependencies"
    fi
    
    cd "$PROJECT_ROOT"
}

# =============================================================================
# Docker Build Functions
# =============================================================================

build_docker_images() {
    print_section "Building Docker Images"
    
    cd "${PROJECT_ROOT}"
    
    log_info "Building all Docker images..."
    
    # Get list of services from docker-compose
    local services
    services=$(docker compose config --services 2>/dev/null || docker-compose config --services 2>/dev/null || echo "")
    
    if [[ -z "$services" ]]; then
        log_error "Could not get services from docker-compose.yml"
        return 1
    fi
    
    # Build images
    if docker compose build 2>/dev/null || docker-compose build; then
        log_success "All Docker images built successfully"
    else
        log_error "Failed to build Docker images"
        return 1
    fi
    
    cd "$PROJECT_ROOT"
}

# =============================================================================
# Database Initialization Functions
# =============================================================================

init_postgres_db() {
    print_section "Initializing PostgreSQL Database"
    
    local max_attempts=30
    local attempt=1
    
    while [[ $attempt -le $max_attempts ]]; do
        if docker exec legal-ai-postgres pg_isready &> /dev/null; then
            log_success "PostgreSQL is ready"
            
            # Run Alembic migrations
            log_info "Running Alembic migrations..."
            if docker exec legal-ai-auth-service alembic upgrade head 2>/dev/null || \
               (cd "${PROJECT_ROOT}/services/auth-service" && alembic upgrade head) 2>/dev/null; then
                log_success "Database migrations completed"
            else
                log_warning "Migration command not available or already applied, skipping"
            fi
            
            return 0
        fi
        
        echo -ne "${CYAN}Waiting for PostgreSQL${NC} (${attempt}/${max_attempts})\r"
        sleep 2
        ((attempt++))
    done
    
    log_error "PostgreSQL did not become ready in time"
    return 1
}

init_qdrant() {
    print_section "Initializing Qdrant Collections"
    
    local max_attempts=30
    local attempt=1
    
    # Wait for Qdrant to be ready
    while [[ $attempt -le $max_attempts ]]; do
        if curl -s http://localhost:6333/readiness &> /dev/null; then
            log_success "Qdrant is ready"
            
            # Create default collection if needed
            log_info "Creating default collections..."
            curl -s -X PUT "http://localhost:6333/collections/documents" \
                -H "Content-Type: application/json" \
                -d '{"vectors": {"size": 768, "distance": "Cosine"}}' > /dev/null 2>&1 || true
            
            log_success "Qdrant collections initialized"
            return 0
        fi
        
        echo -ne "${CYAN}Waiting for Qdrant${NC} (${attempt}/${max_attempts})\r"
        sleep 2
        ((attempt++))
    done
    
    log_warning "Qdrant not ready, will initialize later"
}

init_minio() {
    print_section "Initializing MinIO Buckets"
    
    local max_attempts=30
    local attempt=1
    
    # Wait for MinIO to be ready
    while [[ $attempt -le $max_attempts ]]; do
        if curl -s http://localhost:9000/minio/health/ready &> /dev/null; then
            log_success "MinIO is ready"
            
            # Create default buckets
            log_info "Creating MinIO buckets..."
            
            # Install mc (MinIO client) if needed
            if ! command -v mc &> /dev/null; then
                log_info "Installing MinIO client..."
                if [[ "$OSTYPE" == "darwin"* ]]; then
                    brew install minio/stable/minio-mc 2>/dev/null || true
                else
                    curl -O https://dl.min.io/client/mc/release/linux-amd64/mc 2>/dev/null || true
                    chmod +x mc 2>/dev/null || true
                fi
            fi
            
            # Configure and create buckets
            if command -v mc &> /dev/null; then
                mc alias set local http://localhost:9000 minioadmin minioadmin --api S3v4 2>/dev/null || true
                mc mb --ignore-existing local/legalai-documents 2>/dev/null || true
                mc mb --ignore-existing local/legalai-temp 2>/dev/null || true
            fi
            
            log_success "MinIO buckets initialized"
            return 0
        fi
        
        echo -ne "${CYAN}Waiting for MinIO${NC} (${attempt}/${max_attempts})\r"
        sleep 2
        ((attempt++))
    done
    
    log_warning "MinIO not ready, will initialize later"
}

init_airflow() {
    print_section "Initializing Airflow"
    
    local max_attempts=60
    local attempt=1
    
    # Wait for Airflow to be ready
    while [[ $attempt -le $max_attempts ]]; do
        if curl -s http://localhost:8081/health &> /dev/null; then
            log_success "Airflow is ready"
            
            # Initialize Airflow database
            log_info "Initializing Airflow database..."
            docker exec legal-ai-airflow airflow db init 2>/dev/null || true
            
            log_success "Airflow initialized"
            return 0
        fi
        
        echo -ne "${CYAN}Waiting for Airflow${NC} (${attempt}/${max_attempts})\r"
        sleep 3
        ((attempt++))
    done
    
    log_warning "Airflow not ready, will initialize later"
}

init_spark() {
    print_section "Initializing Spark"
    
    local max_attempts=30
    local attempt=1
    
    # Wait for Spark UI to be available
    while [[ $attempt -le $max_attempts ]]; do
        if curl -s http://localhost:8080 &> /dev/null || \
           curl -s http://localhost:4040 &> /dev/null; then
            log_success "Spark UI is accessible"
            return 0
        fi
        
        echo -ne "${CYAN}Waiting for Spark${NC} (${attempt}/${max_attempts})\r"
        sleep 2
        ((attempt++))
    done
    
    log_warning "Spark UI not ready, will initialize later"
}

# =============================================================================
# Main Build Function
# =============================================================================

build_all() {
    print_section "Building LegalAI Services"
    
    mkdir -p "${LOG_DIR}"
    
    # Setup environment
    generate_secrets
    setup_python_env
    install_node_deps
    
    # Build Docker images
    build_docker_images
    
    log_success "Build completed successfully!"
}

# =============================================================================
# Entry Point
# =============================================================================

main() {
    build_all
}

# Run if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi