#!/bin/bash
# Task Management System - Web UI Launcher
# This script starts the web interface with a beautiful terminal UI

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║        🎯 Task Management System - Web UI Launcher            ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Check if we're in a virtual environment
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "🔧 Setting up Python environment..."
    # Try to use uv if available
    if command -v uv &> /dev/null; then
        echo "✅ Using uv for fast package management"
        PYTHON_CMD="uv run python -m"
    else
        PYTHON_CMD="python3 -m"
    fi
else
    echo "✅ Virtual environment detected"
    PYTHON_CMD="python -m"
fi

# Change to script directory
cd "$(dirname "$0")"

echo "🚀 Starting Task Management System Web UI..."
echo ""
echo "───────────────────────────────────────────────────────────────"
echo "  📡 Web Interface: http://localhost:8000"
echo "  📚 API Docs:      http://localhost:8000/api/docs"
echo "  🔧 CLI Access:    task-manager --help"
echo "───────────────────────────────────────────────────────────────"
echo ""
echo "💡 The browser will open automatically in a few seconds..."
echo "   Press CTRL+C to stop the server"
echo ""

# Start the server
$PYTHON_CMD Python02.main serve