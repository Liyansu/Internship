"""
Clipboard Agent - A Python-based clipboard monitoring and processing agent.

Provides modules for configuration, logging, and clipboard monitoring with
support for Windows and Unix-like systems.
"""

__version__ = "0.1.0"

from agent.config import Config
from agent.logging_config import setup_logging, get_logger
from agent.clipboard_monitor import ClipboardMonitor

__all__ = [
    "Config",
    "setup_logging",
    "get_logger",
    "ClipboardMonitor",
]
