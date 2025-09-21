#!/bin/bash
# Task Management System - Package Test Script

echo "🚀 Testing Task Management System Package"
echo "========================================="

# Create test directory
TEST_DIR="/tmp/tms_test_$(date +%s)"
mkdir -p "$TEST_DIR"
cd "$TEST_DIR"

echo "📦 Setting up test environment in: $TEST_DIR"

# Create virtual environment
echo "🔧 Creating Python 3.12 virtual environment..."
uv venv --python 3.12
source .venv/bin/activate

# Install the package
echo "📥 Installing Task Management System..."
uv pip install /Users/willemvandenberg/Queen\ Claude/Python02/.queen/worktrees/001-task-management-system/dist/task_management_system-1.0.0-py3-none-any.whl

# Initialize database
echo "🗄️ Initializing database..."
python3 -c "
import asyncio
from Python02.database.session import db_manager

async def init():
    await db_manager.create_tables()
    print('✅ Database initialized')

asyncio.run(init())
"

echo ""
echo "✨ Testing CLI commands:"
echo "------------------------"

# Test help
echo "1️⃣ Testing help command..."
task-manager --help | head -5

# Test status
echo ""
echo "2️⃣ Testing status command..."
task-manager status

# Test task list (empty)
echo ""
echo "3️⃣ Testing task list (should be empty)..."
task-manager task list

# Test task stats
echo ""
echo "4️⃣ Testing task statistics..."
task-manager task stats

# Create a sample task using Python
echo ""
echo "5️⃣ Creating a sample task..."
python3 -c "
import asyncio
from Python02.database.session import db_manager
from Python02.services.task_service import TaskService
from Python02.models.schemas.task import TaskCreate

async def create_task():
    async for session in db_manager.get_session():
        service = TaskService(session)
        task = await service.create_task(TaskCreate(
            title='Test the packaged CLI',
            category='Testing',
            description='Verify that the packaged CLI works correctly',
            priority='high',
            tags=['test', 'validation']
        ))
        print(f'✅ Created task #{task.id}: {task.title}')

asyncio.run(create_task())
"

# List tasks again
echo ""
echo "6️⃣ Listing tasks (should show 1 task)..."
task-manager task list

echo ""
echo "========================================="
echo "✅ Package test complete!"
echo ""
echo "📍 Test environment location: $TEST_DIR"
echo "💡 To continue testing interactively:"
echo "   cd $TEST_DIR"
echo "   source .venv/bin/activate"
echo "   task-manager task add  # Interactive task creation"
echo ""
echo "🧹 To clean up test environment:"
echo "   rm -rf $TEST_DIR"