"""Logging utilities for Spark jobs."""

import logging
import sys
from typing import Any


def setup_logging(level: str = "INFO") -> logging.Logger:
    """Setup logging for Spark jobs."""
    logger = logging.getLogger("legalai-spark")
    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    handler.setFormatter(formatter)

    logger.addHandler(handler)
    return logger


def get_logger() -> logging.Logger:
    """Get logger instance."""
    return logging.getLogger("legalai-spark")