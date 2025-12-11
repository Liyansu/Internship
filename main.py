#!/usr/bin/env python3
"""Clipboard orchestrator main entry point."""

import argparse
import logging
import os
import sys

from agent.service import ClipboardOrchestrator


def setup_logging(log_level: str = "INFO", log_file: str = None) -> None:
    """
    Setup logging configuration.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        log_file: Optional log file path. If None, logs to console only.
    """
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_level = getattr(logging, log_level.upper(), logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_formatter = logging.Formatter(log_format)
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    # File handler (if specified)
    if log_file:
        try:
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setLevel(log_level)
            file_formatter = logging.Formatter(log_format)
            file_handler.setFormatter(file_formatter)
            root_logger.addHandler(file_handler)
        except Exception as e:
            root_logger.warning(f"Failed to setup file logging: {e}")


def main():
    """Main entry point for the clipboard orchestrator."""
    parser = argparse.ArgumentParser(
        description="Clipboard orchestrator service",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Environment Variables:
  GEMINI_API_KEY        Google Gemini API key (required for processing)
  TELEGRAM_BOT_TOKEN    Telegram bot token (required for notifications)
  TELEGRAM_CHAT_ID      Telegram chat ID (required for notifications)

Example:
  python main.py --interval 5 --log-level INFO
  GEMINI_API_KEY=xxx TELEGRAM_BOT_TOKEN=xxx TELEGRAM_CHAT_ID=123 python main.py
""",
    )

    parser.add_argument(
        "--interval",
        type=float,
        default=5.0,
        help="Polling interval in seconds (default: 5.0)",
    )
    parser.add_argument(
        "--gemini-cooldown",
        type=float,
        default=2.0,
        help="Gemini API rate limit cooldown in seconds (default: 2.0)",
    )
    parser.add_argument(
        "--telegram-cooldown",
        type=float,
        default=1.0,
        help="Telegram API rate limit cooldown in seconds (default: 1.0)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO)",
    )
    parser.add_argument(
        "--log-file",
        default=None,
        help="Log file path (default: log to console only)",
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.log_level, args.log_file)
    logger = logging.getLogger(__name__)

    logger.info("Clipboard Orchestrator Service")
    logger.info(f"Python {sys.version}")

    # Validate required environment variables
    if not os.getenv("GEMINI_API_KEY"):
        logger.warning(
            "GEMINI_API_KEY not set. Clipboard processing will not work."
        )
    if not os.getenv("TELEGRAM_BOT_TOKEN"):
        logger.warning("TELEGRAM_BOT_TOKEN not set. Notifications will not work.")
    if not os.getenv("TELEGRAM_CHAT_ID"):
        logger.warning("TELEGRAM_CHAT_ID not set. Notifications will not work.")

    # Create and run orchestrator
    try:
        orchestrator = ClipboardOrchestrator(
            poll_interval=args.interval,
            gemini_cooldown=args.gemini_cooldown,
            telegram_cooldown=args.telegram_cooldown,
        )
        orchestrator.run()
    except Exception as e:
        logger.exception(f"Failed to run orchestrator: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
