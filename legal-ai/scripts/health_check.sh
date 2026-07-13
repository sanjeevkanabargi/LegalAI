#!/usr/bin/env bash
# =============================================================================
# LegalAI Health Check Script
# =============================================================================
# This script verifies all endpoints and services are healthy.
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

# =============================================================================
# Utility Functions
# =============================================================================

log_info() {
    echo -e "${CYAN}[INFO]${NC} $1"
    echo "[INFO] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
}

log_success() {
    echo -e "${GREEN}[OK]${NC} $1"
    echo "[SUCCESS] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
}

log_error() {
    echo -e "${RED}[FAIL]${NC} $1"
    echo "[ERROR] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
}

log_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
    echo "[WARNING] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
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

check_endpoint() {
    local name="$1"
    local url="$2"
    local expected_status="${3:-200}"
    local timeout="${4:-5}"
    
    local http_code
    http_code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout "$timeout" "$url" 2>/dev/null || echo "000")
    
    if [[ "$http_code" == "$expected_status" ]] || [[ "$http_code" == "200" ]] && [[ "$expected_status" == "200" ]]; then
        log_success "${name}: ${url} (HTTP ${http_code})"
        return 0
    else
        log_error "${name}: ${url} (HTTP ${http_code})"
        return 1
    fi
}

check_container() {
    local container="$1"
    local name="$2"
    
    if docker ps --format '{{.Names}}\t{{.Status}}' 2>/dev/null | grep -q "^${container}\t"; then
        local status
        status=$(docker ps --format '{{.Status}}' --filter "name=${container}" 2>/dev/null | head -1)
        log_success "${name} container: ${status}"
        return 0
    else
        log_error "${name} container: Not running"
        return 1
    fi
}

# =============================================================================
# Service Health Checks
# =============================================================================

check_frontend() {
    print_section "Checking Frontend"
    
    check_endpoint "Frontend" "http://localhost:3000" || true
    check_container "legal-ai-frontend" "Frontend"
}

check_api_gateway() {
    print_section "Checking API Gateway"
    
    check_endpoint "API Gateway Health" "http://localhost:8000/health" || true
    check_endpoint "API Gateway Docs" "http://localhost:8000/docs" || true
    check_container "legal-ai-api-gateway" "API Gateway"
}

check_auth_service() {
    print_section "Checking Auth Service"
    
    check_endpoint "Auth Service Health" "http://localhost:8001/health" || true
    check_container "legal-ai-auth-service" "Auth Service"
}

check_ai_orchestrator() {
    print_section "Checking AI Orchestrator"
    
    check_endpoint "AI Orchestrator Health" "http://localhost:8002/health" || true
    check_container "legal-ai-ai-orchestrator" "AI Orchestrator"
}

check_search_service() {
    print_section "Checking Search Service"
    
    check_endpoint "Search Service Health" "http://localhost:8003/health" || true
    check_container "legal-ai-search-service" "Search Service"
}

check_embedding_service() {
    print_section "Checking Embedding Service"
    
    check_endpoint "Embedding Service Health" "http://localhost:8004/health" || true
    check_container "legal-ai-embedding-service" "Embedding Service"
}

check_crawler_service() {
    print_section "Checking Crawler Service"
    
    check_endpoint "Crawler Service Health" "http://localhost:8005/health" || true
    check_container "legal-ai-crawler-service" "Crawler Service"
}

check_metadata_service() {
    print_section "Checking Metadata Service"
    
    check_endpoint "Metadata Service Health" "http://localhost:8006/health" || true
    check_container "legal-ai-metadata-service" "Metadata Service"
}

check_document_service() {
    print_section "Checking Document Service"
    
    check_endpoint "Document Service Health" "http://localhost:8007/health" || true
    check_container "legal-ai-document-service" "Document Service"
}

check_observability_service() {
    print_section "Checking Observability Service"
    
    check_endpoint "Observability Service Health" "http://localhost:8008/health" || true
    check_container "legal-ai-observability-service" "Observability Service"
}

check_database() {
    print_section "Checking Database Services"
    
    if docker exec legal-ai-postgres pg_isready &> /dev/null; then
        log_success "PostgreSQL: Accepting connections"
    else
        log_error "PostgreSQL: Not accepting connections"
    fi
    check_container "legal-ai-postgres" "PostgreSQL"
    
    if docker exec legal-ai-redis redis-cli ping &> /dev/null; then
        log_success "Redis: Responding to PING"
    else
        log_error "Redis: Not responding"
    fi
    check_container "legal-ai-redis" "Redis"
}

check_vector_db() {
    print_section "Checking Vector Database"
    
    check_endpoint "Qdrant Readiness" "http://localhost:6333/readiness" || true
    check_container "legal-ai-qdrant" "Qdrant"
}

check_minio() {
    print_section "Checking MinIO"
    
    check_endpoint "MinIO Health" "http://localhost:9000/minio/health/ready" || true
    check_container "legal-ai-minio" "MinIO"
}

check_monitoring() {
    print_section "Checking Monitoring Services"
    
    check_endpoint "Grafana Health" "http://localhost:3001/api/health" || true
    check_container "legal-ai-grafana" "Grafana"
    
    check_endpoint "Prometheus Health" "http://localhost:9090/-/healthy" || true
    check_container "legal-ai-prometheus" "Prometheus"
    
    check_endpoint "Loki Ready" "http://localhost:3100/ready" || true
    check_container "legal-ai-loki" "Loki"
    
    check_endpoint "Tempo Ready" "http://localhost:3200/ready" || true
    check_container "legal-ai-tempo" "Tempo"
}

check_airflow() {
    print_section "Checking Airflow"
    
    check_endpoint "Airflow Health" "http://localhost:8081/health" || true
    check_container "legal-ai-airflow" "Airflow"
}

check_spark() {
    print_section "Checking Spark"
    
    check_endpoint "Spark Master UI" "http://localhost:8080" || true
    check_endpoint "Spark Web UI" "http://localhost:4040" || true
    check_container "legal-ai-spark-master" "Spark Master"
    check_container "legal-ai-spark-worker" "Spark Worker"
}

# =============================================================================
# Summary Functions
# =============================================================================

print_service_summary() {
    print_section "LegalAI Service Summary"
    
    echo ""
    echo -e "  ${BOLD}Frontend:${NC}"
    echo -e "    http://localhost:3000"
    echo ""
    echo -e "  ${BOLD}API Gateway (Swagger):${NC}"
    echo -e "    http://localhost:8000/docs"
    echo ""
    echo -e "  ${BOLD}Airflow:${NC}"
    echo -e "    http://localhost:8081"
    echo ""
    echo -e "  ${BOLD}Spark:${NC}"
    echo -e "    http://localhost:8080 (UI)"
    echo -e "    http://localhost:4040 (Web UI)"
    echo ""
    echo -e "  ${BOLD}Grafana:${NC}"
    echo -e "    http://localhost:3001"
    echo ""
    echo -e "  ${BOLD}Prometheus:${NC}"
    echo -e "    http://localhost:9090"
    echo ""
    echo -e "  ${BOLD}MinIO:${NC}"
    echo -e "    http://localhost:9001"
    echo ""
    echo -e "  ${BOLD}Qdrant:${NC}"
    echo -e "    http://localhost:6333/dashboard"
    echo ""
}

# =============================================================================
# Main Health Check Function
# =============================================================================

run_health_checks() {
    print_section "LegalAI Health Check"
    
    mkdir -p "${LOG_DIR}"
    
    local failed=0
    
    # Check all services
    check_database || ((failed++))
    check_vector_db || ((failed++))
    check_minio || ((failed++))
    
    check_monitoring || ((failed++))
    check_airflow || ((failed++))
    check_spark || ((failed++))
    
    check_auth_service || ((failed++))
    check_api_gateway || ((failed++))
    check_ai_orchestrator || ((failed++))
    check_search_service || ((failed++))
    check_embedding_service || ((failed++))
    check_crawler_service || ((failed++))
    check_metadata_service || ((failed++))
    check_document_service || ((failed++))
    check_observability_service || ((failed++))
    
    check_frontend || ((failed++))
    
    echo ""
    if [[ $failed -eq 0 ]]; then
        log_success "All services are healthy!"
    else
        log_warning "${failed} service(s) may have issues"
    fi
    
    print_service_summary
}

# =============================================================================
# Entry Point
# =============================================================================

main() {
    run_health_checks
}

# Run if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi