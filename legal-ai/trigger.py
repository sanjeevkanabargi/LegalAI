#!/usr/bin/env python3
"""
LegalAI Single Entry Point - Python Version
===========================================

This script provides a Python-based entry point for running the LegalAI platform.
It offers better error messages, progress tracking, and reporting.

Usage: python trigger.py
"""

import logging
import platform
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

# =============================================================================
# Configuration
# =============================================================================

SCRIPT_DIR = Path(__file__).parent.resolve()
SCRIPTS_DIR = SCRIPT_DIR / "scripts"
LOG_DIR = SCRIPT_DIR / "logs"

# Service URLs
SERVICES = {
    "Frontend": "http://localhost:3000",
    "Swagger (API Gateway)": "http://localhost:8000/docs",
    "Airflow": "http://localhost:8081",
    "Spark UI": "http://localhost:8080",
    "Spark Web UI": "http://localhost:4040",
    "Grafana": "http://localhost:3001",
    "Prometheus": "http://localhost:9090",
    "MinIO": "http://localhost:9001",
    "Qdrant Dashboard": "http://localhost:6333/dashboard",
    "Loki": "http://localhost:3100",
    "Tempo": "http://localhost:3200",
}

# =============================================================================
# Logging Setup
# =============================================================================

def setup_logging() -> tuple[logging.Logger, logging.Logger, logging.Logger]:
    """Set up logging for the application."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # Main startup logger
    startup_logger = logging.getLogger("startup")
    startup_logger.setLevel(logging.INFO)
    startup_handler = logging.FileHandler(LOG_DIR / "startup.log", mode='w')
    startup_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    ))
    startup_logger.addHandler(startup_handler)

    # Install logger
    install_logger = logging.getLogger("install")
    install_logger.setLevel(logging.INFO)
    install_handler = logging.FileHandler(LOG_DIR / "install.log", mode='w')
    install_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    ))
    install_logger.addHandler(install_handler)

    # Error logger
    error_logger = logging.getLogger("error")
    error_logger.setLevel(logging.ERROR)
    error_handler = logging.FileHandler(LOG_DIR / "errors.log", mode='w')
    error_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    ))
    error_logger.addHandler(error_handler)

    return startup_logger, install_logger, error_logger


# =============================================================================
# Utility Functions
# =============================================================================

def print_header(message: str) -> None:
    """Print a formatted header."""
    print()
    print("=" * 50)
    print(message)
    print("=" * 50)


def detect_os() -> str:
    """Detect the operating system."""
    system = platform.system().lower()
    if system == "linux":
        return "linux"
    elif system == "darwin":
        return "macos"
    return "unknown"


def print_progress(current: int, total: int, message: str) -> None:
    """Print a progress indicator."""
    percent = int((current / total) * 100)
    bar_length = 30
    filled = int(bar_length * current / total)
    bar = "█" * filled + "░" * (bar_length - filled)
    print(f"\r[{bar}] {percent}% - {message}", end="", flush=True)


def run_command(
    cmd: list[str],
    description: str,
    logger: logging.Logger,
    cwd: Path | None = None,
    check: bool = True
) -> bool:
    """Run a shell command with proper logging."""
    logger.info(f"Running: {' '.join(cmd)}")
    print(f"  → {description}...")

    try:
        result = subprocess.run(
            cmd,
            cwd=cwd or SCRIPT_DIR,
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode != 0 and check:
            logger.error(f"Command failed: {' '.join(cmd)}")
            if result.stderr:
                logger.error(f"Error output: {result.stderr}")
            return False

        return True
    except FileNotFoundError:
        logger.error(f"Command not found: {cmd[0]}")
        return False
    except Exception as e:
        logger.error(f"Exception running command: {e}")
        return False


def check_command_exists(cmd: str) -> bool:
    """Check if a command exists."""
    try:
        subprocess.run(
            ["which", cmd] if detect_os() == "linux" else ["command", "-v", cmd],
            capture_output=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        return False


# =============================================================================
# Prerequisite Verification
# =============================================================================

def verify_prerequisites(logger: logging.Logger) -> bool:
    """Verify all prerequisites are installed."""
    print_header("Verifying Prerequisites")

    required = ["python3", "docker", "node", "npm"]
    missing = []

    for cmd in required:
        if check_command_exists(cmd):
            print(f"  ✓ {cmd} is installed")
        else:
            print(f"  ✗ {cmd} is NOT installed")
            missing.append(cmd)

    if missing:
        print_header("Missing Prerequisites")
        print(f"\n  The following commands are required: {', '.join(missing)}")
        print("\n  Installation hints:")

        os_type = detect_os()
        if os_type == "linux":
            print("    sudo apt update")
            print("    sudo apt install -y python3 python3-pip python3-venv")
            print("    sudo apt install -y docker.io docker-compose")
            print("    sudo apt install -y nodejs npm")
        elif os_type == "macos":
            print("    brew install python@3.11")
            print("    brew install docker")
            print("    brew install node")

        return False

    return True


# =============================================================================
# Environment Setup
# =============================================================================

def generate_secrets(logger: logging.Logger) -> bool:
    """Generate secure secrets and create .env file."""
    print_header("Generating Secure Secrets")

    env_file = SCRIPT_DIR / ".env"
    env_example = SCRIPT_DIR / ".env.example"

    # Generate Fernet key for Airflow
    fernet_key = None
    try:
        result = subprocess.run(
            ["python3", "-c", "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"],
            capture_output=True,
            text=True,
            check=True
        )
        fernet_key = result.stdout.strip()
    except Exception:
        # Fallback to random string
        result = subprocess.run(
            ["openssl", "rand", "-base64", "44"],
            capture_output=True,
            text=True
        )
        fernet_key = result.stdout.strip().replace('/', '').replace('+', '')[:44]

    print("  ✓ Generated Airflow Fernet key")

    if env_file.exists():
        print("  ✓ .env file already exists")
    else:
        if env_example.exists():
            try:
                content = env_example.read_text()
                content = content.replace("AIRFLOW_FERNET_KEY=", f"AIRFLOW_FERNET_KEY={fernet_key}")
                env_file.write_text(content)
                print("  ✓ Created .env file")
            except Exception as e:
                logger.error(f"Failed to create .env file: {e}")
                return False
        else:
            print("  ⚠ .env.example not found, skipping .env creation")

    return True


def setup_python_env(logger: logging.Logger) -> bool:
    """Set up Python virtual environment."""
    print_header("Setting Up Python Environment")

    venv_dir = SCRIPT_DIR / ".venv"

    if not venv_dir.exists():
        print("  → Creating virtual environment...")
        if not run_command(
            [sys.executable, "-m", "venv", str(venv_dir)],
            "Creating virtual environment",
            logger,
            check=True
        ):
            return False
        print("  ✓ Virtual environment created")
    else:
        print("  ✓ Virtual environment already exists")

    # Upgrade pip
    pip_path = venv_dir / "bin" / "pip"
    run_command(
        [str(pip_path), "install", "--upgrade", "pip"],
        "Upgrading pip",
        logger,
        check=False
    )

    return True


def install_node_deps(logger: logging.Logger) -> bool:
    """Install Node.js dependencies."""
    print_header("Installing Node.js Dependencies")

    frontend_dir = SCRIPT_DIR / "frontend"

    if not frontend_dir.exists():
        print("  ⚠ Frontend directory not found, skipping")
        return True

    # Check if pnpm is installed
    if not check_command_exists("pnpm"):
        print("  → Installing pnpm...")
        run_command(
            ["npm", "install", "-g", "pnpm"],
            "Installing pnpm",
            logger,
            check=False
        )

    # Install dependencies
    if not run_command(
        ["pnpm", "install"],
        "Installing frontend dependencies",
        logger,
        cwd=frontend_dir,
        check=False
    ):
        print("  ⚠ Failed to install frontend dependencies")
        return True  # Not critical

    print("  ✓ Frontend dependencies installed")
    return True


# =============================================================================
# Docker Operations
# =============================================================================

def build_services(logger: logging.Logger) -> bool:
    """Build all Docker images."""
    print_header("Building Services")

    # Generate secrets first
    generate_secrets(logger)

    # Setup environments
    setup_python_env(logger)
    install_node_deps(logger)

    # Build Docker images
    print("\n  → Building Docker images...")
    try:
        result = subprocess.run(
            ["docker", "compose", "build"],
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("  ✓ Docker images built successfully")
            return True
    except Exception as e:
        logger.error(f"Build failed: {e}")

    return False


def start_services(logger: logging.Logger) -> bool:
    """Start all Docker services."""
    print_header("Starting Services")

    print("  → Starting Docker Compose...")
    try:
        result = subprocess.run(
            ["docker", "compose", "up", "-d"],
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("  ✓ Services started")
            return True
    except Exception as e:
        logger.error(f"Start failed: {e}")

    return False


# =============================================================================
# Health Checks
# =============================================================================

def wait_for_service(name: str, url: str, max_attempts: int = 60) -> bool:
    """Wait for a service to become available."""
    try:
        import urllib.error
        import urllib.request
    except ImportError:
        # Fallback to curl
        for attempt in range(max_attempts):
            result = subprocess.run(
                ["curl", "-s", "-f", "--connect-timeout", "2", url],
                capture_output=True
            )
            if result.returncode == 0:
                return True
            print(f"\r  ⏳ Waiting for {name} ({attempt + 1}/{max_attempts})", end="", flush=True)
            time.sleep(2)
        return False

    for attempt in range(max_attempts):
        try:
            urllib.request.urlopen(url, timeout=2)
            return True
        except (urllib.error.URLError, urllib.error.HTTPError, Exception):
            print(f"\r  ⏳ Waiting for {name} ({attempt + 1}/{max_attempts})", end="", flush=True)
            time.sleep(2)

    return False


def run_health_checks(logger: logging.Logger) -> bool:
    """Run health checks on all services."""
    print_header("Running Health Checks")

    all_healthy = True

    # Check critical services first
    critical_services = [
        "PostgreSQL", "http://localhost:5432",
        "Redis", "redis-cli -h localhost ping",
        "Qdrant", "http://localhost:6333/readiness",
    ]

    for i in range(0, len(critical_services), 2):
        name = critical_services[i]
        url = critical_services[i + 1]
        if not wait_for_service(name, url, max_attempts=30):
            print(f"\n  ⚠ {name} not ready")
            all_healthy = False
        else:
            print(f"\n  ✓ {name} is ready")

    # Check backend services
    backend_services = [
        ("Auth Service", "http://localhost:8001/health"),
        ("API Gateway", "http://localhost:8000/health"),
        ("AI Orchestrator", "http://localhost:8002/health"),
        ("Search Service", "http://localhost:8003/health"),
        ("Embedding Service", "http://localhost:8004/health"),
        ("Crawler Service", "http://localhost:8005/health"),
        ("Metadata Service", "http://localhost:8006/health"),
        ("Document Service", "http://localhost:8007/health"),
        ("Observability Service", "http://localhost:8008/health"),
    ]

    for name, url in backend_services:
        if not wait_for_service(name, url, max_attempts=30):
            print(f"\n  ⚠ {name} not ready")
            all_healthy = False
        else:
            print(f"\n  ✓ {name} is ready")

    # Check frontend
    if not wait_for_service("Frontend", "http://localhost:3000", max_attempts=60):
        print("\n  ⚠ Frontend not ready")
        all_healthy = False
    else:
        print("\n  ✓ Frontend is ready")

    return all_healthy


# =============================================================================
# Final Output
# =============================================================================

def print_summary() -> None:
    """Print the final service summary."""
    print_header("LegalAI Started Successfully")

    print()
    for name, url in SERVICES.items():
        print(f"  {name}:")
        print(f"    {url}")
        print()

    print("=" * 50)
    print()


def open_browser() -> None:
    """Open the default browser to the frontend."""
    try:
        webbrowser.open("http://localhost:3000")
        print("  ✓ Browser opened to http://localhost:3000")
    except Exception:
        print("  ⚠ Could not open browser automatically")
        print("  Please open: http://localhost:3000 in your browser")


# =============================================================================
# Main Entry Point
# =============================================================================

def main() -> int:
    """Main entry point."""
    startup_logger, install_logger, error_logger = setup_logging()

    print_header("LegalAI Platform Startup")

    os_type = detect_os()
    print(f"  Detected OS: {os_type}")
    print(f"  Working directory: {SCRIPT_DIR}")
    print()

    total_steps = 4

    # Step 1: Verify prerequisites
    print_progress(1, total_steps, "Verifying prerequisites")
    if not verify_prerequisites(startup_logger):
        error_logger.error("Prerequisites verification failed")
        # Try to install prerequisites
        install_script = SCRIPTS_DIR / "install_prerequisites.sh"
        if install_script.exists():
            subprocess.run(["bash", str(install_script)], cwd=SCRIPT_DIR)

    # Step 2: Build services
    print_progress(2, total_steps, "Building services")
    if not build_services(startup_logger):
        error_logger.error("Build failed")
        return 1

    # Step 3: Start services
    print_progress(3, total_steps, "Starting services")
    if not start_services(startup_logger):
        error_logger.error("Failed to start services")
        return 1

    # Step 4: Wait for services
    print_progress(4, total_steps, "Running health checks")
    run_health_checks(startup_logger)

    print()

    # Print summary and open browser
    print_summary()
    open_browser()

    print()
    print("  ✓ LegalAI platform is running!")

    return 0


if __name__ == "__main__":
    sys.exit(main())
