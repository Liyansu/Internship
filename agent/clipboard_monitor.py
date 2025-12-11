"""
Clipboard monitoring module.

Provides clipboard polling, debouncing, and content deduplication using hashing.
Supports Windows (pywin32) and Unix-like systems (pyperclip).
"""

import hashlib
import logging
import threading
import time
from typing import Callable, Optional, Dict, Any

try:
    import win32clipboard
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False

try:
    import pyperclip
    HAS_PYPERCLIP = True
except ImportError:
    HAS_PYPERCLIP = False


logger = logging.getLogger(__name__)


class ClipboardMonitor:
    """
    Monitor clipboard for changes with debouncing and deduplication.

    Supports Windows (win32clipboard) and fallback to pyperclip.
    """

    def __init__(
        self,
        polling_interval: float = 2.0,
        debounce_interval: float = 0.5,
    ):
        """
        Initialize clipboard monitor.

        Args:
            polling_interval: Seconds between clipboard checks.
            debounce_interval: Seconds to wait before considering content "stable".
        """
        self.polling_interval = polling_interval
        self.debounce_interval = debounce_interval
        self.last_content_hash: Optional[str] = None
        self.last_change_time: float = 0.0
        self.on_change_callbacks: list[Callable[[str], None]] = []
        self.running = False
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()

    def get_clipboard_content(self) -> str:
        """
        Get current clipboard content.

        Supports Windows (win32clipboard) and fallback to pyperclip.

        Returns:
            Clipboard content as string, or empty string if unavailable.
        """
        try:
            if HAS_WIN32:
                return self._get_clipboard_win32()
            elif HAS_PYPERCLIP:
                return pyperclip.paste()
            else:
                logger.error(
                    "No clipboard library available. "
                    "Install pyperclip or pywin32."
                )
                return ""
        except Exception as e:
            logger.error(f"Error reading clipboard: {e}")
            return ""

    def _get_clipboard_win32(self) -> str:
        """
        Get clipboard content using win32clipboard (Windows only).

        Returns:
            Clipboard content as string.
        """
        try:
            win32clipboard.OpenClipboard()
            try:
                content = win32clipboard.GetClipboardData()
                return content if isinstance(content, str) else ""
            finally:
                win32clipboard.CloseClipboard()
        except Exception as e:
            logger.error(f"Error reading clipboard (win32): {e}")
            return ""

    def hash_content(self, content: str) -> str:
        """
        Generate SHA256 hash of content.

        Args:
            content: Content to hash.

        Returns:
            Hex digest of SHA256 hash.
        """
        return hashlib.sha256(content.encode()).hexdigest()

    def register_callback(self, callback: Callable[[str], None]) -> None:
        """
        Register a callback to be invoked on clipboard content change.

        Args:
            callback: Function that accepts clipboard content string.
        """
        with self._lock:
            self.on_change_callbacks.append(callback)
        logger.debug(f"Registered callback: {callback.__name__}")

    def unregister_callback(self, callback: Callable[[str], None]) -> None:
        """
        Unregister a previously registered callback.

        Args:
            callback: Function to unregister.
        """
        with self._lock:
            if callback in self.on_change_callbacks:
                self.on_change_callbacks.remove(callback)
                logger.debug(f"Unregistered callback: {callback.__name__}")

    def start(self) -> None:
        """Start the clipboard monitoring loop in a background thread."""
        if self.running:
            logger.warning("Clipboard monitor is already running")
            return

        self.running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
        logger.info("Clipboard monitor started")

    def stop(self) -> None:
        """Stop the clipboard monitoring loop."""
        if not self.running:
            logger.warning("Clipboard monitor is not running")
            return

        self.running = False
        if self._thread:
            self._thread.join(timeout=5.0)
        logger.info("Clipboard monitor stopped")

    def _monitor_loop(self) -> None:
        """Main monitoring loop (runs in background thread)."""
        logger.debug(f"Monitor loop starting with {self.polling_interval}s interval")

        while self.running:
            try:
                content = self.get_clipboard_content()
                content_hash = self.hash_content(content)

                # Check if content has changed
                if content_hash != self.last_content_hash:
                    self.last_change_time = time.time()
                    self.last_content_hash = content_hash

                # Check if debounce interval has passed
                if (
                    self.last_content_hash is not None
                    and time.time() - self.last_change_time >= self.debounce_interval
                ):
                    # Content is stable, invoke callbacks
                    if content:
                        self._invoke_callbacks(content)
                    # Reset to avoid re-invoking
                    self.last_content_hash = None

                time.sleep(self.polling_interval)

            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")
                time.sleep(self.polling_interval)

    def _invoke_callbacks(self, content: str) -> None:
        """
        Invoke all registered callbacks with clipboard content.

        Args:
            content: Clipboard content.
        """
        with self._lock:
            callbacks = self.on_change_callbacks.copy()

        for callback in callbacks:
            try:
                callback(content)
            except Exception as e:
                logger.error(f"Error invoking callback {callback.__name__}: {e}")

    def is_running(self) -> bool:
        """
        Check if monitor is running.

        Returns:
            True if monitor loop is active.
        """
        return self.running
