"""
Configuration loader for the clipboard agent.

Supports loading configuration from:
- .env files (via python-dotenv)
- YAML files (via PyYAML)
- Environment variables (direct)
"""

import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

from dotenv import load_dotenv


logger = logging.getLogger(__name__)


class Config:
    """Configuration container for the clipboard agent."""

    def __init__(self):
        """Initialize configuration with defaults."""
        self.google_api_key: str = ""
        self.telegram_bot_token: str = ""
        self.telegram_chat_id: str = ""
        self.polling_interval_seconds: float = 2.0
        self.rate_limit_requests_per_minute: int = 30
        self.log_level: str = "INFO"
        self.log_file_path: str = "logs/clipboard_agent.log"
        self.log_rotation_backup_count: int = 5

    def load_from_env(self, env_file: Optional[str] = ".env") -> None:
        """
        Load configuration from .env file and environment variables.

        Args:
            env_file: Path to .env file. If it exists, it will be loaded.
        """
        if env_file and os.path.exists(env_file):
            load_dotenv(env_file)
            logger.info(f"Loaded configuration from {env_file}")

        self.google_api_key = os.getenv("GOOGLE_API_KEY", "")
        self.telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.telegram_chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
        self.polling_interval_seconds = self._parse_float(
            os.getenv("POLLING_INTERVAL_SECONDS", "2")
        )
        self.rate_limit_requests_per_minute = self._parse_int(
            os.getenv("RATE_LIMIT_REQUESTS_PER_MINUTE", "30")
        )
        self.log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        self.log_file_path = os.getenv("LOG_FILE_PATH", "logs/clipboard_agent.log")
        self.log_rotation_backup_count = self._parse_int(
            os.getenv("LOG_ROTATION_BACKUP_COUNT", "5")
        )

    def load_from_yaml(self, config_file: str) -> None:
        """
        Load configuration from YAML file.

        Args:
            config_file: Path to YAML configuration file.

        Raises:
            ImportError: If PyYAML is not installed.
            FileNotFoundError: If config file does not exist.
        """
        if not HAS_YAML:
            raise ImportError("PyYAML is required to load YAML configuration files")

        if not os.path.exists(config_file):
            raise FileNotFoundError(f"Configuration file not found: {config_file}")

        with open(config_file, "r") as f:
            data = yaml.safe_load(f) or {}

        self.google_api_key = data.get("google_api_key", self.google_api_key)
        self.telegram_bot_token = data.get("telegram_bot_token", self.telegram_bot_token)
        self.telegram_chat_id = data.get("telegram_chat_id", self.telegram_chat_id)
        self.polling_interval_seconds = float(
            data.get("polling_interval_seconds", self.polling_interval_seconds)
        )
        self.rate_limit_requests_per_minute = int(
            data.get("rate_limit_requests_per_minute", self.rate_limit_requests_per_minute)
        )
        self.log_level = data.get("log_level", self.log_level).upper()
        self.log_file_path = data.get("log_file_path", self.log_file_path)
        self.log_rotation_backup_count = int(
            data.get("log_rotation_backup_count", self.log_rotation_backup_count)
        )

        logger.info(f"Loaded configuration from {config_file}")

    def load(self, config_file: Optional[str] = None, env_file: str = ".env") -> None:
        """
        Load configuration with fallback chain.

        Priority:
        1. YAML file (if config_file is provided)
        2. .env file (if it exists)
        3. Environment variables

        Args:
            config_file: Optional path to YAML configuration file.
            env_file: Path to .env file.
        """
        if config_file:
            self.load_from_yaml(config_file)
        else:
            self.load_from_env(env_file)

    def normalize_paths(self, base_dir: str = ".") -> None:
        """
        Normalize configuration paths to be relative to base_dir.

        Args:
            base_dir: Base directory for relative paths. Defaults to current directory.
        """
        if not os.path.isabs(self.log_file_path):
            self.log_file_path = os.path.join(base_dir, self.log_file_path)

        log_dir = os.path.dirname(self.log_file_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
            logger.debug(f"Created log directory: {log_dir}")

    def validate(self) -> bool:
        """
        Validate that required configuration values are set.

        Returns:
            True if all required configs are valid, False otherwise.
        """
        required_fields = {
            "google_api_key": self.google_api_key,
            "telegram_bot_token": self.telegram_bot_token,
            "telegram_chat_id": self.telegram_chat_id,
        }

        missing = [k for k, v in required_fields.items() if not v]

        if missing:
            logger.warning(f"Missing required configuration: {', '.join(missing)}")
            return False

        if self.polling_interval_seconds <= 0:
            logger.warning("polling_interval_seconds must be positive")
            return False

        if self.rate_limit_requests_per_minute <= 0:
            logger.warning("rate_limit_requests_per_minute must be positive")
            return False

        return True

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary.

        Returns:
            Dictionary representation of configuration.
        """
        return {
            "google_api_key": "***" if self.google_api_key else "",
            "telegram_bot_token": "***" if self.telegram_bot_token else "",
            "telegram_chat_id": self.telegram_chat_id,
            "polling_interval_seconds": self.polling_interval_seconds,
            "rate_limit_requests_per_minute": self.rate_limit_requests_per_minute,
            "log_level": self.log_level,
            "log_file_path": self.log_file_path,
            "log_rotation_backup_count": self.log_rotation_backup_count,
        }

    @staticmethod
    def _parse_int(value: str, default: int = 0) -> int:
        """Parse string to integer with fallback to default."""
        try:
            return int(value)
        except (ValueError, TypeError):
            logger.warning(f"Failed to parse integer value: {value}, using default: {default}")
            return default

    @staticmethod
    def _parse_float(value: str, default: float = 0.0) -> float:
        """Parse string to float with fallback to default."""
        try:
            return float(value)
        except (ValueError, TypeError):
            logger.warning(f"Failed to parse float value: {value}, using default: {default}")
            return default
