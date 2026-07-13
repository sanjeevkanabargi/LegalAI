#!/usr/bin/env bash
# =============================================================================
# LegalAI Single Entry Point
# =============================================================================
# This is the main entry point for running LegalAI locally.
# Just run: ./trigger.sh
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

# Paths
readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPTS_DIR="${SCRIPT_DIR}/scripts"
readonly LOG_DIR="${SCRIPT_DIR}/logs"

# Log files
readonly STARTUP_LOG="${LOG_DIR}/startup.log"
readonly INSTALL_LOG="${LOG_DIR}/install.log"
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
# Error Handling
# =============================================================================

handle_error() {
    local line_no=$1
    local command="${BASH_COMMAND:-unknown}"
    
    echo ""
    echo -e "${RED}=========================================${NC}"
    echo -e "${RED}ERROR: Command failed${NC}"
    echo -e "${RED}=========================================${NC}"
    echo -e "  Line: ${line_no}"
    echo -e "  Command: ${command}"
    echo ""
    echo -e "${YELLOW}Possible solutions:${NC}"
    echo -e "  1. Check if Docker is running: ${CYAN}docker info${NC}"
    echo -e "  2. Check available disk space: ${CYAN}df -h${NC}"
    echo -e "  3. Check memory: ${CYAN}free -h${NC} (Linux) or ${CYAN}vm_stat${NC} (macOS)"
    echo -e "  4. Run reset: ${CYAN}./scripts/reset.sh${NC}"
    echo ""
    echo -e "Check logs at: ${LOG_DIR}/errors.log"
    echo ""
    
    # Show containers that failed
    echo -e "${YELLOW}Failed containers:${NC}"
    docker ps -a --filter "status=exited" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null || true
    
    exit 1
}

trap 'handle_error ${LINENO}' ERR

# =============================================================================
# Main Execution Flow
# =============================================================================

main() {
    # Create log directory
    mkdir -p "${LOG_DIR}"
    
    # Initialize log files
    echo "=== LegalAI Startup Log - $(date) ===" > "${STARTUP_LOG}"
    echo "=== LegalAI Install Log - $(date) ===" > "${INSTALL_LOG}"
    echo "=== LegalAI Error Log - $(date) ===" > "${ERROR_LOG}"
    
    print_section "LegalAI Platform Startup"
    
    log_info "Detected OS: ${OSTYPE:-unknown}"
    log_info "Working directory: ${SCRIPT_DIR}"
    
    echo ""
    
    # Step 1: Verify Environment
    log_info "Step 1/4: Verifying environment..."
    if [[ -x "${SCRIPTS_DIR}/verify_environment.sh" ]]; then
        "${SCRIPTS_DIR}/verify_environment.sh" || {
            log_warning "Environment verification had issues"
            log_info "Attempting to install prerequisites..."
            "${SCRIPTS_DIR}/install_prerequisites.sh" || {
                log_warning "Could not install all prerequisites automatically. Continuing anyway..."
                log_warning "Required tools will be installed in Docker containers."
            }
        }
    else
        log_error "verify_environment.sh not found or not executable"
        exit 1
    fi
    
    # Step 2: Build Services
    log_info "Step 2/4: Building services..."
    if [[ -x "${SCRIPTS_DIR}/build_services.sh" ]]; then
        "${SCRIPTS_DIR}/build_services.sh" || {
            log_error "Build failed"
            exit 1
        }
    else
        log_error "build_services.sh not found or not executable"
        exit 1
    fi
    
    # Step 3: Start Docker Compose
    print_section "Starting Docker Compose"
    
    cd "${SCRIPT_DIR}"
    
    log_info "Starting all services..."
    
    # Try docker compose v2 first, fallback to docker-compose v1
    if docker compose up -d 2>/dev/null; then
        log_success "Started all services using docker compose"
    elif docker-compose up -d; then
        log_success "Started all services using docker-compose"
    else
        log_error "Failed to start Docker services"
        exit 1
    fi
    
    cd "${SCRIPT_DIR}"
    
    # Step 4: Wait for Services
    log_info "Step 3/4: Waiting for services to be healthy..."
    if [[ -x "${SCRIPTS_DIR}/wait_for_services.sh" ]]; then
        "${SCRIPTS_DIR}/wait_for_services.sh" || {
            log_warning "Some services may not be fully ready"
        }
    else
        log_error "wait_for_services.sh not found or not executable"
    fi
    
    # Step 5: Health Check
    log_info "Step 4/4: Running health checks..."
    if [[ -x "${SCRIPTS_DIR}/health_check.sh" ]]; then
        "${SCRIPTS_DIR}/health_check.sh" || {
            log_warning "Some services may have issues"
        }
    else
        log_error "health_check.sh not found or not executable"
    fi
    
    # Print final summary
    print_section "LegalAI Started Successfully"
    
    echo ""
    echo -e "  ${BOLD}Frontend:${NC}"
    echo -e "    http://localhost:3000"
    echo ""
    echo -e "  ${BOLD}Swagger (API Gateway):${NC}"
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
    echo -e "  ${BOLD}Loki:${NC}"
    echo -e "    http://localhost:3100"
    echo ""
    echo -e "  ${BOLD}Tempo:${NC}"
    echo -e "    http://localhost:3200"
    echo ""
    echo -e "${BOLD}=========================================${NC}"
    echo ""
    
    # Open browser automatically
    log_info "Opening browser..."
    if command -v open &> /dev/null; then
        open "http://localhost:3000" 2>/dev/null || log_warning "Could not open browser"
    elif command -v xdg-open &> /dev/null; then
        xdg-open "http://localhost:3000" 2>/dev/null || log_warning "Could not open browser"
    else
        log_info "Please open: http://localhost:3000 in your browser"
    fi
    
    echo ""
    log_success "LegalAI platform is running!"
    echo ""
}

# =============================================================================
# Entry Point
# =============================================================================

main "$@"