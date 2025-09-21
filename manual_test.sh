#!/bin/bash
# Quick manual testing script for Task Management System

echo "🎯 Starting Manual CLI Tests..."
echo

echo "1. Check application status"
uv run python src/Python02/main.py status
echo

echo "2. List tasks (should be empty)"
uv run python src/Python02/main.py task list
echo

echo "3. Show statistics"
uv run python src/Python02/main.py task stats
echo

echo "4. Test help system"
uv run python src/Python02/main.py --help
echo

echo "5. Test task help"
uv run python src/Python02/main.py task --help
echo

echo "✅ Basic commands working!"
echo "Now try interactive commands:"
echo "  uv run python src/Python02/main.py task add"
echo "  uv run python src/Python02/main.py task list"
echo "  uv run python src/Python02/main.py task show [ID]"