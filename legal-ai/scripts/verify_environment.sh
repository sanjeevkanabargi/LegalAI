#!/usr/bin/env bash
# =============================================================================
# LegalAI Environment Verification Script
# =============================================================================
# This script verifies the system environment and checks for required tools.
# It supports Linux and macOS and automatically detects the OS.
# =============================================================================

set -Eeuo pipefail

# Colors for output
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly CYAN='\033[0;36m'
readonly NC='\033[0m' # No Color
readonly BOLD='\033[1m'

# Log files
readonly LOG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../logs" && pwd)"
readonly INSTALL_LOG="${LOG_DIR}/install.log"
readonly ERROR_LOG="${LOG_DIR}/errors.log"

# Minimum versions
readonly MIN_PYTHON="3.11"
readonly MIN_DOCKER_COMPOSE="2.0.0"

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

# =============================================================================
# OS Detection
# =============================================================================

detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    else
        echo "unknown"
    fi
}

get_os_info() {
    local os
    os=$(detect_os)
    case "$os" in
        linux)
            if [[ -f /etc/os-release ]]; then
                . /etc/os-release
                echo "${PRETTY_NAME:-Linux}"
            else
                echo "Linux"
            fi
            ;;
        macos)
            echo "macOS $(sw_vers -productVersion 2>/dev/null || echo 'unknown')"
            ;;
        *)
            echo "Unknown OS"
            ;;
    esac
}

# =============================================================================
# Version Comparison Functions
# =============================================================================

version_ge() {
    # Returns true if $1 >= $2
    printf '%s\n%s\n' "$2" "$1" | sort -V -C
}

get_python_version() {
    python3 --version 2>&1 | awk '{print $2}'
}

get_docker_compose_version() {
    docker compose version 2>/dev/null | head -1 | awk '{print $4}' | tr -d 'v' || \
    docker-compose --version 2>/dev/null | awk '{print $3}' | tr -d 'v' || \
    echo "0.0.0"
}

# =============================================================================
# Prerequisite Check Functions
# =============================================================================

check_command() {
    local cmd="$1"
    local package="${2:-$1}"
    local install_hint="${3:-}"

    if command -v "$cmd" &> /dev/null; then
        log_success "$cmd is installed"
        return 0
    else
        log_error "$cmd is not installed"
        if [[ -n "$install_hint" ]]; then
            echo -e "  ${YELLOW}Install hint:${NC} $install_hint"
        fi
        return 1
    fi
}

check_python() {
    print_section "Checking Python"

    local missing=()

    if command -v python3 &> /dev/null; then
        local py_version
        py_version=$(get_python_version)
        log_info "Found Python version: ${py_version}"

        if version_ge "$py_version" "$MIN_PYTHON"; then
            log_success "Python version ${py_version} meets minimum requirement (${MIN_PYTHON}+)"
        else
            log_error "Python version ${py_version} is below minimum requirement (${MIN_PYTHON}+)"
            missing+=("python3")
        fi
    else
        log_error "Python3 not found"
        missing+=("python3")
    fi

    if [[ ${#missing[@]} -gt 0 ]]; then
        return 1
    fi
    return 0
}

check_docker() {
    print_section "Checking Docker"

    local missing=()

    if command -v docker &> /dev/null; then
        local docker_version
        docker_version=$(docker --version 2>&1 | awk '{print $3}' | tr -d ',')
        log_success "Docker is installed (version ${docker_version})"

        if docker info &> /dev/null; then
            log_success "Docker daemon is running"
        else
            log_error "Docker daemon is not running"
            echo -e "  ${YELLOW}Start Docker with:${NC}"
            local os
            os=$(detect_os)
            case "$os" in
                macos) echo "    open -a Docker" ;;
                linux) echo "    sudo systemctl start docker" ;;
                *) echo "    Start Docker manually" ;;
            esac
            missing+=("docker-daemon")
        fi
    else
        log_error "Docker not found"
        missing+=("docker")
    fi

    if command -v docker-compose &> /dev/null || docker compose version &> /dev/null; then
        local dc_version
        dc_version=$(get_docker_compose_version)
        log_info "Docker Compose version: ${dc_version}"

        if version_ge "$dc_version" "$MIN_DOCKER_COMPOSE"; then
            log_success "Docker Compose version ${dc_version} meets minimum requirement (${MIN_DOCKER_COMPOSE}+)"
        else
            log_warning "Docker Compose version ${dc_version} may be below minimum (${MIN_DOCKER_COMPOSE}+)"
        fi
    else
        log_error "Docker Compose not found"
        missing+=("docker-compose")
    fi

    if [[ ${#missing[@]} -gt 0 ]]; then
        return 1
    fi
    return 0
}

check_node() {
    print_section "Checking Node.js and npm"

    local missing=()

    if command -v node &> /dev/null; then
        local node_version
        node_version=$(node --version 2>&1 | tr -d 'v')
        log_success "Node.js is installed (version ${node_version})"
    else
        log_error "Node.js not found"
        missing+=("node")
    fi

    if command -v npm &> /dev/null; then
        local npm_version
        npm_version=$(npm --version 2>&1)
        log_success "npm is installed (version ${npm_version})"
    else
        log_error "npm not found"
        missing+=("npm")
    fi

    if [[ ${#missing[@]} -gt 0 ]]; then
        return 1
    fi
    return 0
}

check_git() {
    print_section "Checking Git"

    if check_command "git" "git" "Install git: apt install git / brew install git"; then
        return 0
    fi
    return 1
}

check_pnpm() {
    print_section "Checking pnpm"

    if check_command "pnpm" "pnpm" "Install pnpm: npm install -g pnpm"; then
        return 0
    fi
    return 1
}

check_java() {
    print_section "Checking Java"

    if command -v java &> /dev/null; then
        local java_version
        java_version=$(java -version 2>&1 | head -1 | awk -F '"' '{print $2}')
        log_info "Found Java version: ${java_version}"

        # Check for Java 17
        if [[ "$java_version" == 17* ]] || version_ge "$java_version" "17"; then
            log_success "Java ${java_version} meets minimum requirement (17+)"
            return 0
        else
            log_warning "Java version ${java_version} may be below recommended 17+"
            return 0
        fi
    else
        log_error "Java not found"
        echo -e "  ${YELLOW}Install Java 17:${NC}"
        local os
        os=$(detect_os)
        case "$os" in
            macos) echo "    brew install openjdk@17" ;;
            linux) echo "    sudo apt install openjdk-17-jdk" ;;
            *) echo "    Install Java 17 from your package manager" ;;
        esac
        return 1
    fi
}

check_curl() {
    print_section "Checking curl"

    if check_command "curl" "curl" "Install curl: apt install curl / brew install curl"; then
        return 0
    fi
    return 1
}

check_wget() {
    print_section "Checking wget"

    if check_command "wget" "wget" "Install wget: apt install wget / brew install wget"; then
        return 0
    fi
    return 1
}

check_openssl() {
    print_section "Checking OpenSSL"

    if check_command "openssl" "openssl" "Install OpenSSL: apt install openssl / brew install openssl"; then
        return 0
    fi
    return 1
}

check_spark() {
    print_section "Checking Spark"

    if command -v spark-submit &> /dev/null; then
        local spark_version
        spark_version=$(spark-submit --version 2>&1 | head -1)
        log_success "Spark is installed: ${spark_version}"
        return 0
    elif [[ -d "/opt/spark" ]] || [[ -d "$HOME/spark" ]]; then
        log_success "Spark installation found in /opt/spark or ~/spark"
        return 0
    else
        log_warning "Spark not found - will use Docker container for Spark instead"
        return 0
    fi
}

check_airflow() {
    print_section "Checking Airflow"

    if command -v airflow &> /dev/null; then
        local airflow_version
        airflow_version=$(airflow version 2>&1)
        log_success "Airflow is installed (version ${airflow_version})"
        return 0
    else
        log_warning "Airflow not found - will use Docker container for Airflow instead"
        return 0
    fi
}

# =============================================================================
# Main Verification Function
# =============================================================================

verify_all_dependencies() {
    print_section "LegalAI Environment Verification"

    log_info "Detected OS: $(get_os_info)"
    echo ""

    local failed=()

    # Critical dependencies (required for basic operation)
    check_python || failed+=("python3")
    check_docker || failed+=("docker")
    check_node || failed+=("node")

    # Additional tools
    check_pnpm || true  # Not critical, will install if needed
    check_git || true
    check_java || true  # Not critical, Spark runs in Docker
    check_curl || true
    check_wget || true
    check_openssl || true
    check_spark || true  # Not critical, Spark runs in Docker
    check_airflow || true  # Not critical, Airflow runs in Docker

    echo ""
    if [[ ${#failed[@]} -gt 0 ]]; then
        print_section "Missing Critical Dependencies"
        for dep in "${failed[@]}"; do
            log_error "Missing: $dep"
        done
        echo ""
        log_info "Please install missing dependencies and run this script again."
        return 1
    fi

    log_success "All critical dependencies are satisfied!"
    return 0
}

# =============================================================================
# Installation Hints
# =============================================================================

print_install_hints() {
    print_section "Installation Hints"

    local os
    os=$(detect_os)

    case "$os" in
        linux)
            echo -e "${CYAN}Install all required packages on Linux:${NC}"
            echo "  sudo apt update"
            echo "  sudo apt install -y python3 python3-pip python3-venv python3.11"
            echo "  sudo apt install -y docker.io docker-compose"
            echo "  sudo apt install -y nodejs npm"
            echo "  sudo apt install -y curl wget openssl openjdk-17-jdk"
            echo ""
            echo "  Or use snap for Docker:"
            echo "  sudo snap install docker"
            ;;
        macos)
            echo -e "${CYAN}Install all required packages on macOS:${NC}"
            echo "  brew install python@3.11"
            echo "  brew install docker"
            echo "  brew install node"
            echo "  brew install curl wget openssl openjdk@17"
            echo ""
            echo "  Or use a single command:"
            echo "  brew install python@3.11 docker node curl wget openssl openjdk@17"
            ;;
        *)
            echo "Please install the required packages for your operating system."
            ;;
    esac
}

# =============================================================================
# Entry Point
# =============================================================================

main() {
    mkdir -p "${LOG_DIR}"

    if ! verify_all_dependencies; then
        echo ""
        print_install_hints
        exit 1
    fi
}

# Run if executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi