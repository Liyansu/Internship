"""Gemini API client module."""

import logging
import os
from typing import Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class GeminiClient:
    """Client for Google Gemini API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini client.

        Args:
            api_key: Google Gemini API key. If None, reads from GEMINI_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not provided or set in environment")
        self._last_request_time = None
        self._rate_limit_cooldown = 1  # seconds between requests
        self._model = "gemini-2.0-flash"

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

    def process_clipboard(self, content: str) -> Optional[str]:
        """
        Process clipboard content through Gemini API.

        Args:
            content: The clipboard content to process.

        Returns:
            Gemini's response, or None if processing failed.
        """
        if not self.api_key:
            logger.error("Cannot process clipboard: GEMINI_API_KEY not set")
            return None

        if not content or not content.strip():
            logger.debug("Skipping empty/whitespace clipboard content")
            return None

        try:
            import google.generativeai as genai

            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self._model)

            # Wait for rate limit if necessary
            self._wait_for_rate_limit()

            # Create a prompt for processing clipboard content
            prompt = f"Analyze and summarize the following clipboard content:\n\n{content}\n\nProvide a brief, actionable summary."

            response = model.generate_content(prompt)
            self._last_request_time = datetime.now()

            if response.text:
                logger.info(f"Successfully processed clipboard content via Gemini")
                return response.text
            else:
                logger.warning("Gemini returned empty response")
                return None

        except ImportError:
            logger.error(
                "google-generativeai not installed. Install with: pip install google-generativeai"
            )
            return None
        except Exception as e:
            logger.error(f"Failed to process clipboard with Gemini: {e}")
            return None

    def set_rate_limit(self, cooldown_seconds: float):
        """
        Set the rate limit cooldown between API requests.

        Args:
            cooldown_seconds: Cooldown period in seconds.
        """
        self._rate_limit_cooldown = cooldown_seconds
        logger.debug(f"Rate limit cooldown set to {cooldown_seconds}s")
