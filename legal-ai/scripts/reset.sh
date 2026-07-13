#!/usr/bin/env bash
# =============================================================================
# LegalAI Reset Script
# =============================================================================
# This script removes all containers, volumes, networks, and generated files.
# Use this to start fresh.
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

# =============================================================================
# Utility Functions
# =============================================================================

log_info() {
    echo -e "${CYAN}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_section() {
    echo ""
    echo -e "${BOLD}${BLUE}=========================================${NC}"
    echo -e "${BOLD}${BLUE}$1${NC}"
    echo -e "${BOLD}${BLUE}=========================================${NC}"
}

confirm() {
    local prompt="$1"
    local response
    
    echo -e -n "${YELLOW}${prompt} (y/N):${NC} "
    read -r response
    
    case "$response" in
        [yY][eE][sS]|[yY])
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}

# =============================================================================
# Reset Functions
# =============================================================================

remove_containers() {
    print_section "Removing Docker Containers"
    
    cd "${PROJECT_ROOT}"
    
    # Stop and remove all containers
    if docker compose ps -q &> /dev/null 2>&1; then
        docker compose rm -fs 2>/dev/null || true
    fi
    
    if docker-compose ps -q &> /dev/null 2>&1; then
        docker-compose rm -fs 2>/dev/null || true
    fi
    
    log_success "Containers removed"
}

remove_volumes() {
    print_section "Removing Docker Volumes"
    
    # Remove all LegalAI-related volumes
    local volumes
    volumes=$(docker volume ls -q 2>/dev/null | grep -E "legal" || true)
    
    if [[ -n "$volumes" ]]; then
        for vol in $volumes; do
            log_info "Removing volume: $vol"
            docker volume rm "$vol" 2>/dev/null || true
        done
        log_success "Volumes removed"
    else
        log_info "No LegalAI volumes found"
    fi
}

remove_networks() {
    print_section "Removing Docker Networks"
    
    # Remove the LegalAI network
    if docker network ls --filter name=legal-ai-network &> /dev/null 2>&1; then
        docker network rm legal-ai-network 2>/dev/null || true
        log_success "Network removed"
    else
        log_info "No LegalAI network found"
    fi
}

remove_python_venv() {
    print_section "Removing Python Virtual Environment"
    
    if [[ -d "${PROJECT_ROOT}/.venv" ]]; then
        rm -rf "${PROJECT_ROOT}/.venv"
        log_success "Removed .venv directory"
    else
        log_info "No virtual environment found"
    fi
}

remove_node_modules() {
    print_section "Removing Node Modules"
    
    # Remove frontend node_modules
    if [[ -d "${PROJECT_ROOT}/frontend/node_modules" ]]; then
        rm -rf "${PROJECT_ROOT}/frontend/node_modules"
        log_success "Removed frontend/node_modules"
    else
        log_info "No frontend node_modules found"
    fi
    
    # Remove .pnpm-store if exists
    if [[ -d "${PROJECT_ROOT}/.pnpm-store" ]]; then
        rm -rf "${PROJECT_ROOT}/.pnpm-store"
        log_success "Removed .pnpm-store"
    fi
}

remove_generated_files() {
    print_section "Removing Generated Files"
    
    # Remove .env if it exists
    if [[ -f "${PROJECT_ROOT}/.env" ]]; then
        rm -f "${PROJECT_ROOT}/.env"
        log_success "Removed .env file"
    fi
    
    # Remove __pycache__ directories
    find "${PROJECT_ROOT}" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    
    # Remove .pyc files
    find "${PROJECT_ROOT}" -type f -name "*.pyc" -delete 2>/dev/null || true
    
    log_success "Generated files cleaned"
}

remove_caches() {
    print_section "Removing Caches"
    
    # Remove logs (optional - ask user)
    if [[ -d "${PROJECT_ROOT}/logs" ]]; then
        if confirm "Remove log files?"; then
            rm -rf "${PROJECT_ROOT}/logs"
            log_success "Removed logs directory"
        fi
    fi
    
    # Remove Docker build cache (not the volumes)
    log_info "Cleaning Docker build cache..."
    docker builder prune -f 2>/dev/null || true
    
    log_success "Caches cleaned"
}

# =============================================================================
# Main Reset Function
# =============================================================================

main() {
    print_section "LegalAI Platform Reset"
    
    echo ""
    echo -e "${RED}WARNING: This will remove:${NC}"
    echo -e "  - All Docker containers"
    echo -e "  - All Docker volumes (including database data)"
    echo -e "  - All Docker networks"
    echo -e "  - Python virtual environment"
    echo -e "  - Node.js modules"
    echo -e "  - Generated .env file"
    echo ""
    echo -e "${YELLOW}This action is irreversible!${NC}"
    echo ""
    
    if ! confirm "Are you sure you want to reset LegalAI?"; then
        echo -e "${CYAN}Reset cancelled.${NC}"
        exit 0
    fi
    
    remove_containers
    remove_volumes
    remove_networks
    
    remove_python_venv
    remove_node_modules
    
    remove_generated_files
    remove_caches
    
    echo ""
    log_success "LegalAI platform has been reset!"
    echo ""
    echo -e "${CYAN}To start fresh, run:${NC}"
    echo -e "  ./trigger.sh"
}

# Run if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi