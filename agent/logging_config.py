"""
Logging configuration for the clipboard agent.

Provides setup for rotating logs to disk and console output.
"""

import logging
import logging.handlers
import os
from typing import Optional


def setup_logging(
    log_file: str,
    log_level: str = "INFO",
    backup_count: int = 5,
    max_bytes: int = 10485760,  # 10MB
    format_string: Optional[str] = None,
) -> logging.Logger:
    """
    Set up logging with both file and console handlers.

    Args:
        log_file: Path to log file.
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        backup_count: Number of backup log files to keep.
        max_bytes: Maximum file size before rotation (default 10MB).
        format_string: Log format string. If None, uses default format.

    Returns:
        Configured logger instance.
    """
    if format_string is None:
        format_string = (
            "[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s"
        )

    formatter = logging.Formatter(format_string)

    # Ensure log directory exists
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)

    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Remove existing handlers to avoid duplicates
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
    )
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    return root_logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the given name.

    Args:
        name: Logger name (typically __name__).

    Returns:
        Logger instance.
    """
    return logging.getLogger(name)
