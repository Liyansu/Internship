"""Clipboard monitoring module."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class ClipboardMonitor:
    """Monitor system clipboard for content changes."""

    def __init__(self):
        """Initialize clipboard monitor."""
        self._clipboard = None
        self._last_content = None

    def get_content(self) -> Optional[str]:
        """
        Get current clipboard content.

        Returns:
            Clipboard content as string, or None if unable to read.
        """
        try:
            try:
                import pyperclip

                content = pyperclip.paste()
                return content
            except ImportError:
                logger.debug("pyperclip not available, trying platform-specific methods")
                import sys
                import subprocess

                if sys.platform == "win32":
                    result = subprocess.run(
                        ["powershell", "-Command", "Get-Clipboard"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    return result.stdout if result.returncode == 0 else None
                elif sys.platform == "darwin":
                    result = subprocess.run(
                        ["pbpaste"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    return result.stdout if result.returncode == 0 else None
                elif sys.platform == "linux":
                    result = subprocess.run(
                        ["xclip", "-selection", "clipboard", "-o"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    return result.stdout if result.returncode == 0 else None
        except Exception as e:
            logger.error(f"Failed to get clipboard content: {e}")
            return None

    def is_changed(self) -> bool:
        """
        Check if clipboard content has changed.

        Returns:
            True if content changed, False otherwise.
        """
        current = self.get_content()
        changed = current != self._last_content
        if changed:
            self._last_content = current
        return changed

    def get_last_content(self) -> Optional[str]:
        """
        Get the last known clipboard content.

        Returns:
            Last clipboard content, or None.
        """
        return self._last_content
