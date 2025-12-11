"""Clipboard orchestrator service."""

import logging
import signal
import sys
import time
from typing import Optional

from agent.clipboard import ClipboardMonitor
from agent.gemini import GeminiClient
from agent.telegram import TelegramClient

logger = logging.getLogger(__name__)


class ClipboardOrchestrator:
    """Orchestrates clipboard monitoring, Gemini processing, and Telegram notifications."""

    def __init__(
        self,
        poll_interval: float = 5.0,
        gemini_cooldown: float = 2.0,
        telegram_cooldown: float = 1.0,
    ):
        """
        Initialize the clipboard orchestrator.

        Args:
            poll_interval: Polling interval in seconds (default: 5.0).
            gemini_cooldown: Rate limit cooldown for Gemini API in seconds (default: 2.0).
            telegram_cooldown: Rate limit cooldown for Telegram API in seconds (default: 1.0).
        """
        self.poll_interval = poll_interval
        self.running = False

        # Initialize clients
        self.clipboard = ClipboardMonitor()
        self.gemini = GeminiClient()
        self.telegram = TelegramClient()

        # Set rate limits
        self.gemini.set_rate_limit(gemini_cooldown)
        self.telegram.set_rate_limit(telegram_cooldown)

        # Metrics
        self.stats = {
            "clipboard_checks": 0,
            "clipboard_changes": 0,
            "gemini_processed": 0,
            "gemini_errors": 0,
            "telegram_sent": 0,
            "telegram_errors": 0,
            "service_start_time": None,
        }

    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, shutting down gracefully...")
            self.stop()

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        # Windows compatibility
        if sys.platform == "win32":
            signal.signal(signal.CTRL_C_EVENT, signal_handler)
            signal.signal(signal.CTRL_BREAK_EVENT, signal_handler)

    def _is_empty_or_whitespace(self, content: Optional[str]) -> bool:
        """
        Check if content is empty or only whitespace.

        Args:
            content: Content to check.

        Returns:
            True if empty or whitespace, False otherwise.
        """
        return not content or not content.strip()

    def _process_clipboard_change(self, content: str):
        """
        Process a clipboard change.

        Args:
            content: The clipboard content to process.
        """
        # Guard: skip empty or whitespace content
        if self._is_empty_or_whitespace(content):
            logger.debug("Skipping empty or whitespace clipboard content")
            return

        logger.info(f"Clipboard changed. Content length: {len(content)}")
        self.stats["clipboard_changes"] += 1

        # Call Gemini to process the content
        logger.debug("Sending clipboard content to Gemini...")
        gemini_response = self.gemini.process_clipboard(content)

        if gemini_response is None:
            logger.error("Gemini processing failed")
            self.stats["gemini_errors"] += 1
            return

        self.stats["gemini_processed"] += 1
        logger.info("Gemini processing successful")

        # Format the response for Telegram
        message = self._format_telegram_message(
            original=content, gemini_response=gemini_response
        )

        # Send via Telegram
        logger.debug("Sending formatted message via Telegram...")
        if self.telegram.send_message(message):
            self.stats["telegram_sent"] += 1
            logger.info("Telegram notification sent")
        else:
            logger.error("Failed to send Telegram notification")
            self.stats["telegram_errors"] += 1

    def _format_telegram_message(
        self, original: str, gemini_response: str, max_original_length: int = 500
    ) -> str:
        """
        Format a message for Telegram.

        Args:
            original: Original clipboard content.
            gemini_response: Response from Gemini.
            max_original_length: Maximum length for original content preview.

        Returns:
            Formatted message for Telegram.
        """
        original_preview = original
        if len(original_preview) > max_original_length:
            original_preview = original_preview[:max_original_length] + "..."

        message = f"<b>📋 Clipboard Analysis</b>\n\n"
        message += f"<b>Original:</b>\n<code>{original_preview}</code>\n\n"
        message += f"<b>Analysis:</b>\n{gemini_response}"

        return message

    def _log_stats(self):
        """Log current service statistics."""
        elapsed = (
            time.time() - self.stats["service_start_time"]
            if self.stats["service_start_time"]
            else 0
        )
        logger.info(
            f"Stats - Clipboard checks: {self.stats['clipboard_checks']}, "
            f"Changes: {self.stats['clipboard_changes']}, "
            f"Gemini processed: {self.stats['gemini_processed']}, "
            f"Telegram sent: {self.stats['telegram_sent']}, "
            f"Errors - Gemini: {self.stats['gemini_errors']}, "
            f"Telegram: {self.stats['telegram_errors']}, "
            f"Uptime: {elapsed:.0f}s"
        )

    def run(self):
        """Run the clipboard orchestrator service."""
        self.running = True
        self.setup_signal_handlers()
        self.stats["service_start_time"] = time.time()

        logger.info(
            f"Starting clipboard orchestrator (poll interval: {self.poll_interval}s)"
        )

        stats_interval = 300  # Log stats every 5 minutes
        last_stats_time = time.time()

        try:
            while self.running:
                try:
                    # Check clipboard for changes
                    self.stats["clipboard_checks"] += 1

                    if self.clipboard.is_changed():
                        content = self.clipboard.get_last_content()
                        if content:
                            self._process_clipboard_change(content)

                    # Log stats periodically
                    current_time = time.time()
                    if current_time - last_stats_time >= stats_interval:
                        self._log_stats()
                        last_stats_time = current_time

                    # Sleep before next poll
                    time.sleep(self.poll_interval)

                except Exception as e:
                    logger.exception(f"Error in polling loop: {e}")
                    # Continue running despite the error
                    time.sleep(self.poll_interval)

        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        except Exception as e:
            logger.exception(f"Unexpected error in service loop: {e}")
        finally:
            self.stop()

    def stop(self):
        """Stop the orchestrator service gracefully."""
        if not self.running:
            return

        self.running = False
        logger.info("Stopping clipboard orchestrator...")

        # Log final stats
        self._log_stats()

        logger.info("Clipboard orchestrator stopped")
