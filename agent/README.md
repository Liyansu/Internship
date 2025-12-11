# Clipboard Agent

A Python-based clipboard monitoring and processing agent with support for Windows and Unix-like systems.

## Features

- **Cross-platform clipboard monitoring**: Supports Windows (win32clipboard) and Unix-like systems (pyperclip)
- **Configuration management**: Load settings from `.env`, YAML files, or environment variables
- **Rotating logs**: Configurable file and console logging with automatic rotation
- **Debouncing and deduplication**: Built-in polling with content hashing to avoid duplicate processing
- **Extensible callbacks**: Register custom handlers for clipboard changes
- **Type hints**: Full type hints for better IDE support and code clarity

## Installation

1. Create a virtual environment (recommended):

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

### Using .env file

1. Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

2. Edit `.env` with your API keys and settings:

```env
GOOGLE_API_KEY=your_google_api_key_here
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_chat_id_here
POLLING_INTERVAL_SECONDS=2
RATE_LIMIT_REQUESTS_PER_MINUTE=30
LOG_LEVEL=INFO
LOG_FILE_PATH=logs/clipboard_agent.log
```

### Using YAML file

Create a `config.yaml` file:

```yaml
google_api_key: your_key_here
telegram_bot_token: your_token_here
telegram_chat_id: your_chat_id_here
polling_interval_seconds: 2
rate_limit_requests_per_minute: 30
log_level: INFO
log_file_path: logs/clipboard_agent.log
log_rotation_backup_count: 5
```

Load it in your code:

```python
config = Config()
config.load(config_file="config.yaml")
```

## Usage

### Basic Usage

Run the main agent:

```bash
python main.py
```

### Custom Integration

```python
from config import Config
from logging_config import setup_logging, get_logger
from clipboard_monitor import ClipboardMonitor

# Load configuration
config = Config()
config.load_from_env(".env")
config.normalize_paths()

# Set up logging
setup_logging(
    log_file=config.log_file_path,
    log_level=config.log_level,
)
logger = get_logger(__name__)

# Create and configure monitor
monitor = ClipboardMonitor(
    polling_interval=config.polling_interval_seconds,
    debounce_interval=0.5,
)

# Register callback
def on_clipboard_change(content):
    logger.info(f"Clipboard changed: {len(content)} chars")
    # Process clipboard content...

monitor.register_callback(on_clipboard_change)

# Start monitoring
monitor.start()

# ... your agent logic ...

# Stop when done
monitor.stop()
```

### Bootstrap Test

Verify configuration and logging setup:

```bash
python test_bootstrap.py
```

## Module Reference

### `config.py`

Configuration loader supporting `.env` files, YAML, and environment variables.

**Key Classes:**
- `Config`: Container for agent configuration with loading, validation, and normalization methods

**Example:**
```python
config = Config()
config.load_from_env(".env")
config.validate()
config.normalize_paths()
print(config.to_dict())
```

### `logging_config.py`

Rotating file and console logging setup.

**Key Functions:**
- `setup_logging()`: Initialize logger with file and console handlers
- `get_logger()`: Get a logger instance

**Example:**
```python
root_logger = setup_logging(
    log_file="logs/app.log",
    log_level="DEBUG",
    backup_count=5,
)
logger = get_logger(__name__)
logger.info("Hello, world!")
```

### `clipboard_monitor.py`

Clipboard polling with debouncing and deduplication.

**Key Classes:**
- `ClipboardMonitor`: Monitors clipboard for changes with callback support

**Features:**
- `get_clipboard_content()`: Read clipboard (supports Windows and Unix)
- `register_callback()`: Register handler for clipboard changes
- `start()`: Begin monitoring in background thread
- `stop()`: Stop monitoring
- `hash_content()`: Generate content hash for deduplication

**Example:**
```python
monitor = ClipboardMonitor(polling_interval=2.0)
monitor.register_callback(lambda content: print(f"New content: {content}"))
monitor.start()
# ... later ...
monitor.stop()
```

## Platform Support

### Windows

- **Native support**: Uses `pywin32` (win32clipboard) for native clipboard access
- **Fallback**: pyperclip if win32clipboard unavailable

### Unix-like Systems (Linux, macOS)

- **Supported**: Uses `pyperclip` for clipboard access
- Requires clipboard utilities: `xclip` (Linux) or built-in macOS support

## Dependencies

- **pyperclip**: Cross-platform clipboard access
- **pywin32**: Windows-specific clipboard access (Windows only)
- **google-generativeai**: Google Generative AI integration
- **python-telegram-bot**: Telegram bot functionality
- **python-dotenv**: Environment variable loading
- **PyYAML**: YAML configuration support

## License

MIT License (or your project's license)
