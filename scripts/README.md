# Clipboard Orchestrator Scripts

This directory contains launcher scripts and configuration templates for running the Clipboard Orchestrator service.

## Contents

### `run_agent.bat` - Windows Batch Launcher
Windows-friendly launcher script for the clipboard orchestrator service.

**Usage:**
```batch
scripts\run_agent.bat
scripts\run_agent.bat --interval 10 --log-level DEBUG
scripts\run_agent.bat --help
```

**Features:**
- Automatic dependency installation
- Environment variable configuration
- Logging to %APPDATA%\ClipboardOrchestrator\service.log by default
- Command-line argument parsing

### `run_agent_scheduler.xml` - Windows Task Scheduler Template
XML template for registering the service as a Windows Task Scheduler task for automatic startup.

**Setup Instructions:**
1. Open Windows Task Scheduler
2. Right-click on "Task Scheduler Library" → "Create Task From Template"
3. Select this XML file
4. Edit the task to set your user account and password
5. Save and enable the task

**Configuration:**
- Triggers: At user logon (with 1-minute delay)
- Runs with highest available privileges
- Auto-restarts on failure
- Execution time limit: Unlimited

## Quick Start

### Windows
1. Set environment variables:
   ```batch
   set GEMINI_API_KEY=your_api_key
   set TELEGRAM_BOT_TOKEN=your_bot_token
   set TELEGRAM_CHAT_ID=your_chat_id
   ```

2. Run the service:
   ```batch
   scripts\run_agent.bat
   ```

3. (Optional) Register as a Windows service:
   - Copy `run_agent.bat` to `%USERPROFILE%\ClipboardOrchestrator\`
   - Import `run_agent_scheduler.xml` into Task Scheduler

### Linux/macOS
```bash
export GEMINI_API_KEY=your_api_key
export TELEGRAM_BOT_TOKEN=your_bot_token
export TELEGRAM_CHAT_ID=your_chat_id
python main.py --interval 5 --log-level INFO
```

## Logging

- **Windows**: `%APPDATA%\ClipboardOrchestrator\service.log`
- **Linux/macOS**: Specify with `--log-file` argument
- **Console**: Always logs to stdout

## Troubleshooting

- **Module not found**: Run `pip install -r requirements.txt`
- **xclip not found (Linux)**: Install with `sudo apt-get install xclip`
- **API key errors**: Verify environment variables are set
- **Clipboard access errors**: Check system clipboard permissions

See `AGENT_SETUP.md` for detailed documentation.
