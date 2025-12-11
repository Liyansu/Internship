"""Telegram bot client module."""

import logging
import os
from typing import Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class TelegramClient:
    """Client for Telegram Bot API."""

    def __init__(
        self, bot_token: Optional[str] = None, chat_id: Optional[str] = None
    ):
        """
        Initialize Telegram client.

        Args:
            bot_token: Telegram bot token. If None, reads from TELEGRAM_BOT_TOKEN env var.
            chat_id: Telegram chat ID to send messages to. If None, reads from TELEGRAM_CHAT_ID.
        """
        self.bot_token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")

        if not self.bot_token:
            logger.warning("TELEGRAM_BOT_TOKEN not provided or set in environment")
        if not self.chat_id:
            logger.warning("TELEGRAM_CHAT_ID not provided or set in environment")

        self._last_request_time = None
        self._rate_limit_cooldown = 0.5  # seconds between requests
        self._api_base = "https://api.telegram.org"

    def _check_rate_limit(self) -> bool:
        """
        Check if we should make a request based on rate limiting.

        Returns:
            True if we can make a request, False if still in cooldown.
        """
        if self._last_request_time is None:
            return True

        elapsed = (datetime.now() - self._last_request_time).total_seconds()
        return elapsed >= self._rate_limit_cooldown

    def _wait_for_rate_limit(self):
        """Wait until rate limit cooldown period has passed."""
        if self._last_request_time is None:
            return

        elapsed = (datetime.now() - self._last_request_time).total_seconds()
        if elapsed < self._rate_limit_cooldown:
            wait_time = self._rate_limit_cooldown - elapsed
            logger.debug(f"Rate limiting: waiting {wait_time:.2f}s")

    def send_message(self, message: str) -> bool:
        """
        Send a message via Telegram.

        Args:
            message: The message to send.

        Returns:
            True if message sent successfully, False otherwise.
        """
        if not self.bot_token or not self.chat_id:
            logger.error("Cannot send message: bot token or chat ID not set")
            return False

        if not message or not message.strip():
            logger.debug("Skipping empty message")
            return False

        try:
            import requests

            # Wait for rate limit if necessary
            self._wait_for_rate_limit()

            url = f"{self._api_base}/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "HTML",
            }

            response = requests.post(url, json=payload, timeout=10)
            self._last_request_time = datetime.now()

            if response.status_code == 200:
                logger.info(f"Successfully sent Telegram message to {self.chat_id}")
                return True
            else:
                logger.error(
                    f"Failed to send Telegram message. Status: {response.status_code}, Response: {response.text}"
                )
                return False

        except ImportError:
            logger.error("requests not installed. Install with: pip install requests")
            return False
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")
            return False

    def set_rate_limit(self, cooldown_seconds: float):
        """
        Set the rate limit cooldown between API requests.

        Args:
            cooldown_seconds: Cooldown period in seconds.
        """
        self._rate_limit_cooldown = cooldown_seconds
        logger.debug(f"Rate limit cooldown set to {cooldown_seconds}s")

    def format_message(self, title: str, content: str, max_length: int = 4096) -> str:
        """
        Format a message for Telegram.

        Args:
            title: Message title.
            content: Message content.
            max_length: Maximum message length (Telegram limit is 4096).

        Returns:
            Formatted message suitable for Telegram.
        """
        formatted = f"<b>{title}</b>\n\n{content}"

        if len(formatted) > max_length:
            formatted = formatted[: max_length - 3] + "..."
            logger.warning(f"Message truncated to {max_length} characters")

        return formatted
