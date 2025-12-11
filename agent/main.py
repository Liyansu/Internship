"""
Main entry point for the clipboard agent.

Demonstrates configuration loading, logging setup, and clipboard monitoring.
"""

import os
import sys
import signal
from pathlib import Path

from config import Config
from logging_config import setup_logging, get_logger
from clipboard_monitor import ClipboardMonitor


logger = None


def handle_clipboard_change(content: str) -> None:
    """
    Handle clipboard content change.

    Args:
        content: New clipboard content.
    """
    logger.info(f"Clipboard changed (length: {len(content)} chars)")
    logger.debug(f"Content preview: {content[:100]}...")


def signal_handler(sig, frame):
    """Handle interrupt signal."""
    logger.info("Shutdown signal received")
    sys.exit(0)


def main():
    """Main agent loop."""
    global logger

    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)

    # Load configuration
    config = Config()
    config.load_from_env(".env")
    config.normalize_paths()

    # Set up logging
    logger = setup_logging(
        log_file=config.log_file_path,
        log_level=config.log_level,
        backup_count=config.log_rotation_backup_count,
    )
    logger = get_logger(__name__)

    logger.info("=" * 50)
    logger.info("Clipboard Agent Started")
    logger.info("=" * 50)

    # Log configuration (with secrets masked)
    logger.info("Configuration loaded:")
    for key, value in config.to_dict().items():
        logger.debug(f"  {key}: {value}")

    # Initialize clipboard monitor
    monitor = ClipboardMonitor(
        polling_interval=config.polling_interval_seconds,
        debounce_interval=config.polling_interval_seconds * 0.25,
    )

    # Register clipboard change handler
    monitor.register_callback(handle_clipboard_change)

    # Start monitoring
    try:
        monitor.start()
        logger.info("Clipboard monitoring started")
        logger.info("Press Ctrl+C to exit")

        # Keep the main thread alive
        while True:
            import time
            time.sleep(1)

    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
    finally:
        monitor.stop()
        logger.info("Clipboard Agent Stopped")
        logger.info("=" * 50)


if __name__ == "__main__":
    main()
