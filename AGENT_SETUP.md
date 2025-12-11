# Clipboard Orchestrator Service Setup Guide

The Clipboard Orchestrator is a background service that monitors your system clipboard, processes clipboard content using Google Gemini AI, and sends formatted analysis via Telegram.

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key
- Telegram bot token and chat ID
- Internet connection for API calls

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- `google-generativeai` - Google Gemini API client
- `requests` - HTTP client for Telegram API
- `pyperclip` - Cross-platform clipboard access (optional, but recommended)
- `python-dotenv` - Environment variable management (optional)

### 2. Configure API Keys

Set the required environment variables:

#### Windows (Command Prompt)
```batch
set GEMINI_API_KEY=your_gemini_api_key
set TELEGRAM_BOT_TOKEN=your_telegram_bot_token
set TELEGRAM_CHAT_ID=your_telegram_chat_id
```

#### Windows (PowerShell)
```powershell
$env:GEMINI_API_KEY = "your_gemini_api_key"
$env:TELEGRAM_BOT_TOKEN = "your_telegram_bot_token"
$env:TELEGRAM_CHAT_ID = "your_telegram_chat_id"
```

#### Linux/macOS
```bash
export GEMINI_API_KEY="your_gemini_api_key"
export TELEGRAM_BOT_TOKEN="your_telegram_bot_token"
export TELEGRAM_CHAT_ID="your_telegram_chat_id"
```

#### Using .env file
Create a `.env` file in the project root:
```
GEMINI_API_KEY=your_gemini_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

Load it with:
```bash
python -c "from dotenv import load_dotenv; load_dotenv()"
python main.py
```

## Running the Service

### Linux/macOS/Windows (Python)
```bash
# Basic usage
python main.py

# With custom polling interval (in seconds)
python main.py --interval 10

# With debug logging
python main.py --log-level DEBUG

# Log to file
python main.py --log-file ~/clipboard_service.log

# All options
python main.py --interval 5 --log-level INFO --log-file service.log
```

### Windows (Batch Script)
```batch
scripts\run_agent.bat
scripts\run_agent.bat --interval 10 --log-level DEBUG
```

## Running as a Background Service

### Windows Task Scheduler

#### Using the XML Template

1. Open Task Scheduler (search for "Task Scheduler")
2. Right-click on "Task Scheduler Library" → "Create Task From Template"
3. Select `scripts/run_agent_scheduler.xml`
4. Edit the task to set your user account and password
5. Save and enable the task

#### Manual Setup

1. Open Task Scheduler
2. Create Basic Task with:
   - Name: "Clipboard Orchestrator"
   - Trigger: "At log on"
   - Action: Start a program
   - Program: `scripts\run_agent.bat`
   - Start in: Project directory

### Linux/macOS (systemd service)

Create `/etc/systemd/user/clipboard-orchestrator.service`:

```ini
[Unit]
Description=Clipboard Orchestrator Service
After=network.target

[Service]
Type=simple
User=%i
WorkingDirectory=/path/to/project
Environment="GEMINI_API_KEY=your_key"
Environment="TELEGRAM_BOT_TOKEN=your_token"
Environment="TELEGRAM_CHAT_ID=your_chat_id"
ExecStart=/usr/bin/python3 /path/to/project/main.py --interval 5
Restart=always
RestartSec=10

[Install]
WantedBy=default.target
```

Enable and start:
```bash
systemctl --user enable clipboard-orchestrator
systemctl --user start clipboard-orchestrator
```

## Configuration Options

### Command-line Arguments

- `--interval SECONDS` - Polling interval in seconds (default: 5)
- `--gemini-cooldown SECONDS` - Gemini API rate limit cooldown (default: 2)
- `--telegram-cooldown SECONDS` - Telegram API rate limit cooldown (default: 1)
- `--log-level LEVEL` - Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: INFO)
- `--log-file PATH` - Log file path (default: console only)

### Service Behavior

1. **Polling Loop**: Checks clipboard every `--interval` seconds
2. **Change Detection**: Only processes when clipboard content changes
3. **Empty Content Guard**: Skips empty or whitespace-only content
4. **Duplicate Prevention**: Caches last clipboard content to avoid duplicates
5. **Rate Limiting**: Respects API rate limits with configurable cooldowns
6. **Error Handling**: Catches exceptions and continues running
7. **Signal Handling**: Exits gracefully on SIGINT/SIGTERM
8. **Metrics Logging**: Logs statistics every 5 minutes

## Troubleshooting

### Module not found errors
```bash
pip install --upgrade -r requirements.txt
```

### Clipboard access issues
- Linux: Ensure `xclip` is installed: `sudo apt-get install xclip`
- macOS: Use native `pbpaste` (should work automatically)
- Windows: Use native PowerShell (should work automatically)

### API key not working
- Verify the API key is set: `echo $GEMINI_API_KEY` (Linux/macOS) or `echo %GEMINI_API_KEY%` (Windows)
- Check if the API key has valid scopes and is not expired
- Test with: `python -c "import os; print(os.getenv('GEMINI_API_KEY'))"`

### Telegram notifications not working
- Verify bot token is valid and chat ID is correct
- Test with: `python -c "import os; print(os.getenv('TELEGRAM_BOT_TOKEN'), os.getenv('TELEGRAM_CHAT_ID'))"`
- Check if the bot can send messages to the chat

### Service not running in background
- Windows: Check Task Scheduler for errors
- Linux: Use `journalctl --user -u clipboard-orchestrator -f` to view logs
- Check log file for detailed error messages

## Architecture

### Components

1. **ClipboardMonitor** (`agent/clipboard.py`)
   - Monitors system clipboard for changes
   - Handles cross-platform clipboard access
   - Caches last known content to detect changes

2. **GeminiClient** (`agent/gemini.py`)
   - Interfaces with Google Gemini API
   - Implements rate limiting
   - Processes clipboard content and returns analysis

3. **TelegramClient** (`agent/telegram.py`)
   - Sends formatted messages via Telegram Bot API
   - Implements rate limiting
   - Handles message formatting and truncation

4. **ClipboardOrchestrator** (`agent/service.py`)
   - Coordinates all components
   - Implements polling loop
   - Handles errors and signal management
   - Tracks metrics and logs statistics

5. **Main Entry Point** (`main.py`)
   - Parses command-line arguments
   - Sets up logging
   - Initializes and runs orchestrator

## Logging

Logs are written to:
- Console (always)
- File (if `--log-file` is specified)

Log format: `TIMESTAMP - LOGGER_NAME - LEVEL - MESSAGE`

Example log output:
```
2024-01-15 10:30:45,123 - agent.service - INFO - Starting clipboard orchestrator (poll interval: 5s)
2024-01-15 10:30:50,234 - agent.clipboard - INFO - Clipboard changed. Content length: 156
2024-01-15 10:30:52,345 - agent.gemini - INFO - Successfully processed clipboard content via Gemini
2024-01-15 10:30:53,456 - agent.telegram - INFO - Successfully sent Telegram message to 123456789
```

## Performance Considerations

- **Polling Interval**: Shorter intervals (1-2s) use more CPU, longer intervals (10-30s) may miss quick clipboard changes
- **Rate Limits**: API rate limiting prevents hitting service quotas
- **Memory**: Service uses minimal memory (< 50MB typically)
- **Network**: Requires stable internet connection for API calls

## Security

- API keys are read from environment variables (never hardcoded)
- Consider using secure credential storage for production
- Log files may contain sensitive information (restrict access)
- Task Scheduler runs with user privileges (limited access)

## Support

For issues or questions:
1. Check the logs for error messages
2. Verify all environment variables are set
3. Test API keys independently
4. Check internet connectivity
5. Review the troubleshooting section

## License

See LICENSE file for details.
