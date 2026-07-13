#!/usr/bin/env bash
# =============================================================================
# LegalAI Prerequisites Installation Script
# =============================================================================
# This script installs missing prerequisites automatically when possible.
# Supports Linux (apt-based) and macOS (Homebrew).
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
readonly LOG_DIR="$(cd "${SCRIPT_DIR}/../logs" 2>/dev/null && pwd || echo '/tmp')"
readonly INSTALL_LOG="${LOG_DIR}/install.log"
readonly ERROR_LOG="${LOG_DIR}/errors.log"

# =============================================================================
# Utility Functions
# =============================================================================

log_info() {
    echo -e "${CYAN}[INFO]${NC} $1"
    echo "[INFO] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${INSTALL_LOG:-/tmp/install.log}"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
    echo "[SUCCESS] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${INSTALL_LOG:-/tmp/install.log}"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
    echo "[WARNING] $(date '+%Y-%m-%d %H:%M:%S') - $1" >> "${INSTALL_LOG:-/tmp/install.log}"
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

check_command() {
    command -v "$1" &> /dev/null
}

detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    else
        echo "unknown"
    fi
}

# =============================================================================
# Linux (apt-based) Installation Functions
# =============================================================================

install_linux_packages() {
    print_section "Installing Packages on Linux"
    
    if ! check_command "apt"; then
        log_error "apt package manager not found"
        return 1
    fi

    log_info "Updating package lists..."
    sudo apt-get update -qq

    # Update package list
    local packages=()
    
    # Python
    if ! check_command "python3"; then
        packages+=("python3" "python3-pip" "python3-venv" "python3.11")
    fi

    # Docker
    if ! check_command "docker"; then
        log_info "Installing Docker..."
        # Try to install Docker using apt or suggest Docker's official install
        if command -v apt &> /dev/null; then
            sudo apt-get install -y -qq docker.io docker-compose || {
                log_warning "Failed to install docker via apt. Please install Docker manually:"
                echo "  Visit: https://docs.docker.com/engine/install/"
            }
            sudo usermod -aG docker "$USER" 2>/dev/null || true
            log_info "Added $USER to docker group. You may need to log out and back in."
        fi
    fi

    # Node.js and npm
    if ! check_command "node" || ! check_command "npm"; then
        packages+=("nodejs" "npm")
    fi

    # pnpm
    if ! check_command "pnpm"; then
        log_info "Installing pnpm..."
        if check_command "npm"; then
            npm install -g pnpm || log_warning "Failed to install pnpm globally"
        fi
    fi

    # curl, wget, openssl
    for cmd in curl wget openssl git; do
        if ! check_command "$cmd"; then
            packages+=("$cmd")
        fi
    done

    # Java 17
    if ! check_command "java"; then
        packages+=("openjdk-17-jdk")
    fi

    # Install all accumulated packages
    if [[ ${#packages[@]} -gt 0 ]]; then
        log_info "Installing packages: ${packages[*]}"
        sudo apt-get install -y -qq "${packages[@]}" || {
            log_error "Failed to install some packages"
            return 1
        }
    fi

    return 0
}

# =============================================================================
# macOS Installation Functions
# =============================================================================

install_macos_packages() {
    print_section "Installing Packages on macOS"
    
    if ! check_command "brew"; then
        log_error "Homebrew not found. Please install Homebrew first:"
        echo "  /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        return 1
    fi

    log_info "Updating Homebrew..."
    brew update

    # Update package list
    local packages=()
    
    # Python
    if ! check_command "python3" || ! check_command "python@3.11" &> /dev/null; then
        packages+=("python@3.11")
    fi

    # Docker
    if ! check_command "docker"; then
        packages+=("docker")
    fi

    # Node.js
    if ! check_command "node"; then
        packages+=("node")
    fi

    # curl, wget, openssl
    for cmd in curl wget openssl git; do
        if ! check_command "$cmd"; then
            packages+=("$cmd")
        fi
    done

    # Java 17
    if ! check_command "java" || ! brew list --versions openjdk@17 &>/dev/null; then
        packages+=("openjdk@17")
    fi

    # Install all accumulated packages
    if [[ ${#packages[@]} -gt 0 ]]; then
        log_info "Installing packages: ${packages[*]}"
        for pkg in "${packages[@]}"; do
            brew install "$pkg" || log_warning "Failed to install $pkg"
        done
    fi

    # pnpm via npm
    if ! check_command "pnpm"; then
        log_info "Installing pnpm..."
        if check_command "npm"; then
            npm install -g pnpm || log_warning "Failed to install pnpm globally"
        fi
    fi

    return 0
}

# =============================================================================
# Docker Permission Handling
# =============================================================================

ensure_docker_permissions() {
    print_section "Docker Permissions Check"
    
    if check_command "docker"; then
        if docker info &> /dev/null; then
            log_info "Docker daemon is running and accessible"
            return 0
        else
            log_warning "Docker daemon is not running or not accessible"
            
            local os
            os=$(detect_os)
            case "$os" in
                linux)
                    # Check if we can start Docker
                    if command -v systemctl &> /dev/null; then
                        log_info "Attempting to start Docker daemon..."
                        sudo systemctl start docker || {
                            log_error "Failed to start Docker. Please start it manually."
                            echo "  sudo systemctl start docker"
                        }
                    fi
                    ;;
                macos)
                    log_info "Please start Docker Desktop on macOS"
                    echo "  open -a Docker"
                    ;;
            esac
            return 1
        fi
    fi
    return 1
}

# =============================================================================
# Main Installation Function
# =============================================================================

install_prerequisites() {
    print_section "LegalAI Prerequisites Installation"
    
    mkdir -p "${LOG_DIR}"
    
    local os
    os=$(detect_os)
    
    log_info "Detected OS: $os"
    echo ""

    case "$os" in
        linux)
            install_linux_packages
            ;;
        macos)
            install_macos_packages
            ;;
        *)
            log_error "Unsupported operating system: $os"
            log_info "Manual installation required. See README_RUN_LOCAL.md for details."
            return 1
            ;;
    esac

    echo ""
    ensure_docker_permissions

    echo ""
    log_success "Prerequisites installation completed!"
    
    # Verify installations
    print_section "Verifying Installations"
    
    for cmd in python3 docker node npm git curl wget; do
        if check_command "$cmd"; then
            log_success "$cmd is available"
        else
            log_warning "$cmd is still not available"
        fi
    done
}

# =============================================================================
# Entry Point
# =============================================================================

main() {
    install_prerequisites
}

# Run if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi