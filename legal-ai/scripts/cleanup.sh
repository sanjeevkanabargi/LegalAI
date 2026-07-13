#!/usr/bin/env bash
# =============================================================================
# LegalAI Cleanup Script
# =============================================================================
# This script removes dangling Docker images and unused resources.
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
readonly CLEANUP_LOG="${LOG_DIR}/cleanup.log"

# =============================================================================
# Utility Functions
# =============================================================================

log_info() {
    echo -e "${CYAN}[INFO]${NC} $1"
    echo "[INFO] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${CLEANUP_LOG:-/tmp/cleanup.log}"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
    echo "[SUCCESS] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${CLEANUP_LOG:-/tmp/cleanup.log}"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
    echo "[WARNING] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${CLEANUP_LOG:-/tmp/cleanup.log}"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    echo "[ERROR] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${CLEANUP_LOG:-/tmp/cleanup.log}"
}

print_section() {
    echo ""
    echo -e "${BOLD}${BLUE}=========================================${NC}"
    echo -e "${BOLD}${BLUE}$1${NC}"
    echo -e "${BOLD}${BLUE}=========================================${NC}"
}

# =============================================================================
# Cleanup Functions
# =============================================================================

cleanup_docker_images() {
    print_section "Cleaning Up Docker Images"
    
    log_info "Finding dangling images..."
    local dangling
    dangling=$(docker images -q -f "dangling=true" 2>/dev/null || true)
    
    if [[ -n "$dangling" ]]; then
        log_info "Removing ${#dangling[@]} dangling image(s)..."
        docker rmi -f $dangling 2>/dev/null || true
        log_success "Dangling images removed"
    else
        log_info "No dangling images found"
    fi
    
    # Remove unused images (not referenced by any container)
    log_info "Removing unused images..."
    docker image prune -f 2>/dev/null || true
    
    log_success "Docker images cleaned"
}

cleanup_docker_volumes() {
    print_section "Cleaning Up Docker Volumes"
    
    log_info "Finding unused volumes..."
    local unused
    unused=$(docker volume ls -q -f "dangling=true" 2>/dev/null || true)
    
    if [[ -n "$unused" ]]; then
        log_info "Removing ${#unused[@]} unused volume(s)..."
        docker volume rm $unused 2>/dev/null || true
        log_success "Unused volumes removed"
    else
        log_info "No unused volumes found"
    fi
    
    log_success "Docker volumes cleaned"
}

cleanup_docker_networks() {
    print_section "Cleaning Up Docker Networks"
    
    log_info "Finding unused networks..."
    local unused
    unused=$(docker network ls -q -f "dangling=true" 2>/dev/null || true)
    
    if [[ -n "$unused" ]]; then
        log_info "Removing ${#unused[@]} unused network(s)..."
        docker network rm $unused 2>/dev/null || true
        log_success "Unused networks removed"
    else
        log_info "No unused networks found"
    fi
    
    log_success "Docker networks cleaned"
}

cleanup_docker_build_cache() {
    print_section "Cleaning Up Docker Build Cache"
    
    log_info "Pruning Docker build cache..."
    docker builder prune -f 2>/dev/null || true
    
    log_success "Docker build cache cleaned"
}

cleanup_docker_system() {
    print_section "Cleaning Up Docker System"
    
    log_info "Running Docker system prune..."
    docker system prune -f --volumes 2>/dev/null || true
    
    log_success "Docker system cleaned"
}

cleanup_python_cache() {
    print_section "Cleaning Up Python Cache"
    
    if [[ -d "${PROJECT_ROOT}/.venv" ]]; then
        log_info "Cleaning Python cache in virtual environment..."
        find "${PROJECT_ROOT}/.venv" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
        find "${PROJECT_ROOT}/.venv" -type f -name "*.pyc" -delete 2>/dev/null || true
        log_success "Python cache cleaned"
    fi
    
    # Clean project-wide Python cache
    log_info "Cleaning project Python cache..."
    find "${PROJECT_ROOT}" -path "*/node_modules" -prune -o \
        -path "*/.venv" -prune -o \
        -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    
    log_success "Project Python cache cleaned"
}

cleanup_node_cache() {
    print_section "Cleaning Up Node.js Cache"
    
    log_info "Cleaning npm/pnpm cache..."
    if command -v pnpm &> /dev/null; then
        pnpm store prune 2>/dev/null || true
    fi
    
    if command -v npm &> /dev/null; then
        npm cache clean --force 2>/dev/null || true
    fi
    
    log_success "Node.js cache cleaned"
}

# =============================================================================
# Main Cleanup Function
# =============================================================================

main() {
    print_section "LegalAI Cleanup"
    
    mkdir -p "${LOG_DIR}"
    
    cleanup_docker_images
    cleanup_docker_volumes
    cleanup_docker_networks
    cleanup_docker_build_cache
    cleanup_docker_system
    
    cleanup_python_cache
    cleanup_node_cache
    
    echo ""
    log_success "Cleanup completed successfully!"
    echo ""
    
    # Show disk space saved
    if command -v docker &> /dev/null; then
        echo -e "${CYAN}Docker disk usage:${NC}"
        docker system df 2>/dev/null || true
    fi
}

# Run if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi