#!/bin/bash
# Real-time error monitoring for Census Data Query Assistant

echo "🔍 Census Data Query Assistant - Error Monitor"
echo "=============================================="
echo ""

LOG_FILE="/home/runner/workspace/streamlit.log"

# Check if log file exists
if [ ! -f "$LOG_FILE" ]; then
    echo "⚠️  Log file not found: $LOG_FILE"
    echo "Make sure the server is running with logging enabled."
    exit 1
fi

echo "📊 Monitoring: $LOG_FILE"
echo "Press Ctrl+C to stop"
echo ""
echo "🔴 Errors will appear below:"
echo "---"

# Follow log file and filter for errors/warnings
tail -f "$LOG_FILE" | grep --line-buffered -iE "error|exception|traceback|warning|failed|✗" --color=always

