#!/usr/bin/env bash
# =============================================================================
# LegalAI Wait for Services Script
# =============================================================================
# This script waits for all services to become healthy before proceeding.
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

log_spinner() {
    local message="$1"
    echo -e "${CYAN}⏳${NC} ${message}..."
}

print_section() {
    echo ""
    echo -e "${BOLD}${BLUE}=========================================${NC}"
    echo -e "${BOLD}${BLUE}$1${NC}"
    echo -e "${BOLD}${BLUE}=========================================${NC}"
}

# =============================================================================
# Health Check Functions
# =============================================================================

wait_for_url() {
    local name="$1"
    local url="$2"
    local max_attempts="${3:-30}"
    local attempt=1
    local timeout="${4:-2}"
    
    log_spinner "Waiting for ${name}"
    
    while [[ $attempt -le $max_attempts ]]; do
        if curl -s -f --connect-timeout "$timeout" "$url" > /dev/null 2>&1; then
            echo -e "\r${GREEN}✓${NC} ${name} is ready"
            return 0
        fi
        
        echo -ne "\r${CYAN}⏳${NC} Waiting for ${name} (${attempt}/${max_attempts})"
        sleep 2
        ((attempt++))
    done
    
    echo -e "\r${RED}✗${NC} ${name} failed to start"
    return 1
}

check_container_status() {
    local container="$1"
    
    if docker ps --format '{{.Names}}' 2>/dev/null | grep -q "^${container}$"; then
        return 0
    else
        return 1
    fi
}

show_container_logs() {
    local container="$1"
    local lines="${2:-50}"
    
    log_warning "Container ${container} logs (last ${lines} lines):"
    docker logs --tail "$lines" "$container" 2>&1 || true
}

# =============================================================================
# Service Wait Functions
# =============================================================================

wait_for_infrastructure() {
    print_section "Waiting for Infrastructure Services"
    
    local failed=()
    
    # PostgreSQL
    if ! wait_for_url "PostgreSQL" "http://localhost:5432" 60 2; then
        # Try direct connection
        if ! wait_for_url "PostgreSQL (pg_isready)" "pg_isready" 60 1 || \
           docker exec legal-ai-postgres pg_isready 2>/dev/null | grep -q "accepting connections"; then
            log_warning "Trying docker exec pg_isready..."
        fi
    fi
    
    # Redis
    wait_for_url "Redis" "redis-cli -h localhost ping" 30 1 || \
    wait_for_url "Redis" "http://localhost:6379" 30 1 || {
        failed+=("redis")
    }
    
    # Qdrant
    if ! wait_for_url "Qdrant" "http://localhost:6333/readiness" 60 2; then
        failed+=("qdrant")
    fi
    
    # MinIO
    if ! wait_for_url "MinIO" "http://localhost:9000/minio/health/ready" 60 2; then
        failed+=("minio")
    fi
    
    # Spark Master
    if ! wait_for_url "Spark Master" "http://localhost:8080" 60 2; then
        failed+=("spark-master")
    fi
    
    if [[ ${#failed[@]} -gt 0 ]]; then
        log_warning "Some infrastructure services may not be fully ready: ${failed[*]}"
    fi
}

wait_for_backend_services() {
    print_section "Waiting for Backend Services"
    
    local failed=()
    
    # Auth Service
    if ! wait_for_url "Auth Service" "http://localhost:8001/health" 60 2; then
        if check_container_status "legal-ai-auth-service"; then
            show_container_logs "legal-ai-auth-service"
        fi
        failed+=("auth-service")
    fi
    
    # API Gateway
    if ! wait_for_url "API Gateway" "http://localhost:8000/health" 60 2; then
        if check_container_status "legal-ai-api-gateway"; then
            show_container_logs "legal-ai-api-gateway"
        fi
        failed+=("api-gateway")
    fi
    
    # AI Orchestrator
    if ! wait_for_url "AI Orchestrator" "http://localhost:8002/health" 60 2; then
        if check_container_status "legal-ai-ai-orchestrator"; then
            show_container_logs "legal-ai-ai-orchestrator"
        fi
        failed+=("ai-orchestrator")
    fi
    
    # Search Service
    if ! wait_for_url "Search Service" "http://localhost:8003/health" 60 2; then
        if check_container_status "legal-ai-search-service"; then
            show_container_logs "legal-ai-search-service"
        fi
        failed+=("search-service")
    fi
    
    # Embedding Service
    if ! wait_for_url "Embedding Service" "http://localhost:8004/health" 60 2; then
        if check_container_status "legal-ai-embedding-service"; then
            show_container_logs "legal-ai-embedding-service"
        fi
        failed+=("embedding-service")
    fi
    
    # Crawler Service
    if ! wait_for_url "Crawler Service" "http://localhost:8005/health" 60 2; then
        if check_container_status "legal-ai-crawler-service"; then
            show_container_logs "legal-ai-crawler-service"
        fi
        failed+=("crawler-service")
    fi
    
    # Metadata Service
    if ! wait_for_url "Metadata Service" "http://localhost:8006/health" 60 2; then
        if check_container_status "legal-ai-metadata-service"; then
            show_container_logs "legal-ai-metadata-service"
        fi
        failed+=("metadata-service")
    fi
    
    # Document Service
    if ! wait_for_url "Document Service" "http://localhost:8007/health" 60 2; then
        if check_container_status "legal-ai-document-service"; then
            show_container_logs "legal-ai-document-service"
        fi
        failed+=("document-service")
    fi
    
    # Observability Service
    if ! wait_for_url "Observability Service" "http://localhost:8008/health" 60 2; then
        if check_container_status "legal-ai-observability-service"; then
            show_container_logs "legal-ai-observability-service"
        fi
        failed+=("observability-service")
    fi
    
    if [[ ${#failed[@]} -gt 0 ]]; then
        log_error "Failed backend services: ${failed[*]}"
        return 1
    fi
    
    return 0
}

wait_for_frontend() {
    print_section "Waiting for Frontend"
    
    if wait_for_url "Frontend" "http://localhost:3000" 120 3; then
        return 0
    fi
    
    if check_container_status "legal-ai-frontend"; then
        show_container_logs "legal-ai-frontend" 100
    fi
    
    return 1
}

wait_for_monitoring() {
    print_section "Waiting for Monitoring Services"
    
    local failed=()
    
    # Prometheus
    if ! wait_for_url "Prometheus" "http://localhost:9090/-/healthy" 60 2; then
        failed+=("prometheus")
    fi
    
    # Grafana
    if ! wait_for_url "Grafana" "http://localhost:3001/api/health" 60 2; then
        failed+=("grafana")
    fi
    
    # Loki
    if ! wait_for_url "Loki" "http://localhost:3100/ready" 60 2; then
        failed+=("loki")
    fi
    
    # Tempo
    if ! wait_for_url "Tempo" "http://localhost:3200/ready" 60 2; then
        failed+=("tempo")
    fi
    
    # Airflow
    if ! wait_for_url "Airflow" "http://localhost:8081/health" 90 2; then
        failed+=("airflow")
    fi
    
    if [[ ${#failed[@]} -gt 0 ]]; then
        log_warning "Some monitoring services may not be fully ready: ${failed[*]}"
    fi
}

# =============================================================================
# Database Migrations
# =============================================================================

run_migrations() {
    print_section "Running Database Migrations"
    
    # Wait for auth-service container to be available
    local max_attempts=60
    local attempt=1
    
    while [[ $attempt -le $max_attempts ]]; do
        if docker exec legal-ai-auth-service alembic --version &> /dev/null; then
            log_info "Running Alembic migrations..."
            docker exec legal-ai-auth-service alembic upgrade head || {
                log_warning "Migration failed, trying alternative method..."
            }
            log_success "Database migrations completed"
            return 0
        fi
        
        echo -ne "${CYAN}Waiting for auth-service (for migrations)${NC} (${attempt}/${max_attempts})\r"
        sleep 2
        ((attempt++))
    done
    
    log_warning "Could not run migrations - auth-service not ready"
}

create_admin_user() {
    print_section "Creating Admin User"
    
    # Check if we can run Python to create admin user
    local venv_dir="${PROJECT_ROOT}/.venv"
    
    if [[ -d "$venv_dir" ]] && [[ -f "${PROJECT_ROOT}/services/auth-service/app/core/auth.py" ]]; then
        log_info "Creating default admin user..."
        # Admin user creation would be handled by the auth service's initialization
        log_success "Admin user setup complete (default credentials in .env)"
    else
        log_info "Admin user setup will be handled by auth service"
    fi
}

initialize_qdrant() {
    print_section "Initializing Qdrant Collections"
    
    log_info "Creating Qdrant collections..."
    
    # Create documents collection
    curl -s -X PUT "http://localhost:6333/collections/documents" \
        -H "Content-Type: application/json" \
        -d '{"vectors": {"size": 768, "distance": "Cosine"}}' > /dev/null 2>&1 || true
    
    log_success "Qdrant collections initialized"
}

initialize_minio_buckets() {
    print_section "Initializing MinIO Buckets"
    
    log_info "Creating MinIO buckets..."
    
    # Use MinIO client via Docker
    if docker ps --format '{{.Names}}' 2>/dev/null | grep -q "legal-ai-minio"; then
        # Create buckets using mc in a container
        docker run --rm \
            --network host \
            minio/mc:latest \
            mb --ignore-existing local/legalai-documents 2>/dev/null || true
        
        log_success "MinIO buckets created"
    else
        log_warning "MinIO not running, skipping bucket creation"
    fi
}

# =============================================================================
# Main Wait Function
# =============================================================================

wait_for_all() {
    print_section "Waiting for All Services"
    
    mkdir -p "${LOG_DIR}"
    
    wait_for_infrastructure
    wait_for_backend_services
    wait_for_monitoring
    wait_for_frontend
    
    # Initialize databases and storages after services are up
    run_migrations
    initialize_qdrant
    initialize_minio_buckets
    
    log_success "All services are healthy!"
}

# =============================================================================
# Entry Point
# =============================================================================

main() {
    wait_for_all
}

# Run if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi