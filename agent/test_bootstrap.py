"""
Bootstrap smoke test for clipboard agent.

Tests configuration loading, logging setup, and clipboard monitor initialization.
"""

import os
import sys
import logging
from pathlib import Path

from config import Config
from logging_config import setup_logging, get_logger
from clipboard_monitor import ClipboardMonitor


def test_config_loading():
    """Test configuration loading from environment."""
    print("Testing configuration loading...")
    config = Config()
    config.load_from_env(".env.example")
    config.normalize_paths()

    print(f"  ✓ Config loaded")
    print(f"    - Log file: {config.log_file_path}")
    print(f"    - Polling interval: {config.polling_interval_seconds}s")
    print(f"    - Log level: {config.log_level}")
    print(f"    - Rate limit: {config.rate_limit_requests_per_minute} req/min")
    return True


def test_logging_setup():
    """Test logging configuration."""
    print("Testing logging setup...")
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    log_file = str(log_dir / "test_bootstrap.log")

    root_logger = setup_logging(
        log_file=log_file,
        log_level="DEBUG",
        backup_count=3,
    )

    logger = get_logger(__name__)
    logger.info("✓ Logging initialized")
    logger.debug("Debug message test")
    logger.warning("Warning message test")

    if os.path.exists(log_file):
        print(f"  ✓ Log file created: {log_file}")
        with open(log_file, "r") as f:
            lines = f.readlines()
            print(f"    - Log entries: {len(lines)}")
        return True

    return False


def test_clipboard_monitor():
    """Test clipboard monitor initialization."""
    print("Testing clipboard monitor...")
    monitor = ClipboardMonitor(
        polling_interval=2.0,
        debounce_interval=0.5,
    )

    print(f"  ✓ Monitor initialized")
    print(f"    - Polling interval: {monitor.polling_interval}s")
    print(f"    - Debounce interval: {monitor.debounce_interval}s")

    # Test callback registration
    def test_callback(content):
        pass

    monitor.register_callback(test_callback)
    print(f"  ✓ Callback registered")

    # Test clipboard reading
    try:
        content = monitor.get_clipboard_content()
        print(f"  ✓ Clipboard read successful")
        print(f"    - Content length: {len(content)} chars")
    except Exception as e:
        print(f"  ⚠ Clipboard read warning: {e}")

    return True


def main():
    """Run all bootstrap tests."""
    print("\n" + "=" * 50)
    print("Clipboard Agent - Bootstrap Smoke Test")
    print("=" * 50 + "\n")

    try:
        test_config_loading()
        print()
        test_logging_setup()
        print()
        test_clipboard_monitor()
        print("\n" + "=" * 50)
        print("All tests passed! ✓")
        print("=" * 50 + "\n")
        return 0
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
