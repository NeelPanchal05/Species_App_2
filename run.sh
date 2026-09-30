#!/bin/bash

echo "Starting TUI Server Manager..."

# Check if textual is installed, and install if not
echo "Checking for required Python package (textual)..."
python3 -c "import textual" >/dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Textual not found. Installing textual..."
    pip3 install textual
fi

# Run the TUI
python3 tui_runner.py
