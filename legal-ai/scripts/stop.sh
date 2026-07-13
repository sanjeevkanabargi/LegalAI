#!/usr/bin/env bash
# =============================================================================
# LegalAI Stop Script
# =============================================================================
# This script gracefully stops all LegalAI services.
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
    echo -e "${GREEN}[SUCCESS]${NC} $1"
    echo "[SUCCESS] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
    echo "[WARNING] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/startup.log}"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    echo "[ERROR] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${STARTUP_LOG:-/tmp/errors.log}"
}

print_section() {
    echo ""
    echo -e "${BOLD}${BLUE}=========================================${NC}"
    echo -e "${BOLD}${BLUE}$1${NC}"
    echo -e "${BOLD}${BLUE}=========================================${NC}"
}

# =============================================================================
# Stop Functions
# =============================================================================

stop_docker_services() {
    print_section "Stopping Docker Services"
    
    cd "${PROJECT_ROOT}"
    
    if docker compose ps &> /dev/null 2>&1 || docker-compose ps &> /dev/null 2>&1; then
        log_info "Stopping all containers..."
        
        # Try docker compose first (new syntax), fallback to docker-compose
        if docker compose down --remove-orphans 2>/dev/null; then
            log_success "Stopped all containers using docker compose"
        elif docker-compose down --remove-orphans; then
            log_success "Stopped all containers using docker-compose"
        else
            log_warning "Some containers may still be running"
        fi
    else
        log_info "No running containers found"
    fi
    
    cd "$PROJECT_ROOT"
}

stop_frontend() {
    print_section "Stopping Frontend Development Server"
    
    # Kill any frontend dev server running on port 3000
    local pid
    pid=$(lsof -ti:3000 2>/dev/null || true)
    
    if [[ -n "$pid" ]]; then
        log_info "Stopping frontend dev server (PID: $pid)..."
        kill "$pid" 2>/dev/null || true
        log_success "Frontend dev server stopped"
    else
        log_info "No frontend dev server running"
    fi
}

# =============================================================================
# Main Stop Function
# =============================================================================

main() {
    print_section "Stopping LegalAI Platform"
    
    stop_docker_services
    stop_frontend
    
    echo ""
    log_success "LegalAI platform stopped successfully!"
    echo ""
    echo -e "${CYAN}To start again, run:${NC}"
    echo -e "  ./trigger.sh"
    echo ""
    echo -e "${CYAN}To completely reset, run:${NC}"
    echo -e "  ./scripts/reset.sh"
}

# Run if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi