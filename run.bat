@echo off
echo Starting TUI Server Manager...

:: Check if textual is installed, and install if not
echo Checking for required Python package (textual)...
python -c "import textual" >nul 2>&1
if errorlevel 1 (
    echo Textual not found. Installing textual...
    pip install textual
)

:: Run the TUI
python tui_runner.py
