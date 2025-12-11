@echo off
REM Clipboard Orchestrator Agent Launcher for Windows
REM
REM Usage: run_agent.bat [options]
REM
REM Environment Variables (required for full functionality):
REM   GEMINI_API_KEY    - Google Gemini API key
REM   TELEGRAM_BOT_TOKEN - Telegram bot token
REM   TELEGRAM_CHAT_ID  - Telegram chat ID

setlocal enabledelayedexpansion

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
set PROJECT_DIR=%SCRIPT_DIR%..

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to your PATH
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import google.generativeai" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing required packages...
    pip install -r "%PROJECT_DIR%\requirements.txt"
    if %errorlevel% neq 0 (
        echo Error: Failed to install required packages
        pause
        exit /b 1
    )
)

REM Parse command line arguments
set INTERVAL=5
set LOG_LEVEL=INFO
set LOG_FILE=

:parse_args
if "%1"=="" goto end_args
if "%1"=="--interval" (
    set INTERVAL=%2
    shift
    shift
    goto parse_args
)
if "%1"=="--log-level" (
    set LOG_LEVEL=%2
    shift
    shift
    goto parse_args
)
if "%1"=="--log-file" (
    set LOG_FILE=%2
    shift
    shift
    goto parse_args
)
if "%1"=="--help" (
    goto show_help
)
shift
goto parse_args

:end_args
REM Check environment variables
if not defined GEMINI_API_KEY (
    echo Warning: GEMINI_API_KEY environment variable is not set
    echo Set it with: set GEMINI_API_KEY=your_api_key
)
if not defined TELEGRAM_BOT_TOKEN (
    echo Warning: TELEGRAM_BOT_TOKEN environment variable is not set
    echo Set it with: set TELEGRAM_BOT_TOKEN=your_bot_token
)
if not defined TELEGRAM_CHAT_ID (
    echo Warning: TELEGRAM_CHAT_ID environment variable is not set
    echo Set it with: set TELEGRAM_CHAT_ID=your_chat_id
)

REM Set default log file if not specified
if "%LOG_FILE%"=="" (
    set LOG_FILE=%APPDATA%\ClipboardOrchestrator\service.log
    if not exist "%APPDATA%\ClipboardOrchestrator" mkdir "%APPDATA%\ClipboardOrchestrator"
)

echo.
echo Starting Clipboard Orchestrator Service...
echo Interval: %INTERVAL%s
echo Log Level: %LOG_LEVEL%
echo Log File: %LOG_FILE%
echo.

REM Run the orchestrator
cd /d "%PROJECT_DIR%"
python main.py --interval %INTERVAL% --log-level %LOG_LEVEL% --log-file "%LOG_FILE%"

exit /b %errorlevel%

:show_help
echo Usage: run_agent.bat [options]
echo.
echo Options:
echo   --interval SECONDS    Polling interval in seconds (default: 5)
echo   --log-level LEVEL     Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: INFO)
echo   --log-file PATH       Log file path (default: %%APPDATA%%\ClipboardOrchestrator\service.log)
echo   --help                Show this help message
echo.
echo Environment Variables (required):
echo   GEMINI_API_KEY        Google Gemini API key
echo   TELEGRAM_BOT_TOKEN    Telegram bot token
echo   TELEGRAM_CHAT_ID      Telegram chat ID
echo.
echo Example:
echo   set GEMINI_API_KEY=your_api_key
echo   set TELEGRAM_BOT_TOKEN=your_bot_token
echo   set TELEGRAM_CHAT_ID=123456789
echo   run_agent.bat --interval 5 --log-level INFO
exit /b 0
