#!/usr/bin/env python3
"""
Comprehensive CLI Testing Suite for Task Management System
Automatically tests all functionality with sample data
"""

import subprocess
import sys
import time
import json
from pathlib import Path
from datetime import datetime, timedelta


class CLITester:
    def __init__(self):
        self.base_cmd = ["uv", "run", "python", "src/Python02/main.py"]
        self.task_ids = []
        self.test_results = []

    def run_command(self, args, description="", expect_success=True):
        """Run a CLI command and capture results."""
        print(f"🔍 {description}")
        print(f"   Command: {' '.join(self.base_cmd + args)}")

        try:
            result = subprocess.run(
                self.base_cmd + args, capture_output=True, text=True, timeout=10
            )

            success = (
                result.returncode == 0 if expect_success else result.returncode != 0
            )
            status = "✅ PASS" if success else "❌ FAIL"

            print(f"   Result: {status}")
            if result.stdout.strip():
                print(f"   Output: {result.stdout.strip()[:200]}...")
            if result.stderr.strip() and not success:
                print(f"   Error: {result.stderr.strip()[:200]}...")

            self.test_results.append(
                {
                    "description": description,
                    "success": success,
                    "output": result.stdout,
                    "error": result.stderr,
                }
            )

            print()
            return result.stdout, result.stderr, success

        except subprocess.TimeoutExpired:
            print("   Result: ❌ TIMEOUT")
            self.test_results.append(
                {
                    "description": description,
                    "success": False,
                    "output": "",
                    "error": "Command timed out",
                }
            )
            print()
            return "", "Timeout", False

    def create_sample_task(self, title, category, priority="medium", description=""):
        """Create a task programmatically by calling the service directly."""
        # Since interactive commands are hard to automate, we'll use the API directly
        # This simulates what the CLI would do
        import asyncio
        from pathlib import Path

        # Add project root to path
        project_root = Path(__file__).parent
        sys.path.insert(0, str(project_root))

        async def create_task():
            from src.Python02.database.session import db_manager
            from src.Python02.services.task_service import TaskService
            from src.Python02.models.schemas.task import TaskCreate
            from src.Python02.database.models.task import TaskPriority

            priority_map = {
                "low": TaskPriority.LOW,
                "medium": TaskPriority.MEDIUM,
                "high": TaskPriority.HIGH,
                "urgent": TaskPriority.URGENT,
            }

            task_data = TaskCreate(
                title=title,
                description=description,
                category=category,
                priority=priority_map.get(priority, TaskPriority.MEDIUM),
                due_date=datetime.now() + timedelta(days=7),
            )

            async for session in db_manager.get_session():
                service = TaskService(session)
                task = await service.create_task(task_data)
                return task.id

        try:
            task_id = asyncio.run(create_task())
            self.task_ids.append(task_id)
            print(f"✅ Created sample task: {title} (ID: {task_id[:8]})")
            return task_id
        except Exception as e:
            print(f"❌ Failed to create sample task: {e}")
            return None

    def test_basic_commands(self):
        """Test basic non-interactive commands."""
        print("=" * 60)
        print("🎯 TESTING BASIC COMMANDS")
        print("=" * 60)

        # Test app status
        self.run_command(["status"], "Check application status")

        # Test help system
        self.run_command(["--help"], "Main help command")
        self.run_command(["task", "--help"], "Task help command")

        # Test task list (should be empty)
        self.run_command(["task", "list"], "List tasks (empty)")

        # Test stats (should show zeros)
        self.run_command(["task", "stats"], "View statistics (empty)")

    def test_task_operations(self):
        """Test task operations with sample data."""
        print("=" * 60)
        print("📝 TESTING TASK OPERATIONS")
        print("=" * 60)

        # Create sample tasks
        print("Creating sample tasks...")
        self.create_sample_task(
            "Complete project documentation", "Work", "high", "Write comprehensive docs"
        )
        self.create_sample_task(
            "Buy groceries", "Personal", "medium", "Milk, bread, eggs"
        )
        self.create_sample_task(
            "Fix bug in authentication",
            "Development",
            "urgent",
            "Critical security issue",
        )
        self.create_sample_task(
            "Plan weekend trip", "Personal", "low", "Research destinations"
        )

        # Test listing tasks
        self.run_command(["task", "list"], "List all tasks")

        # Test task statistics
        self.run_command(["task", "stats"], "View task statistics")

        if self.task_ids:
            task_id = self.task_ids[0]

            # Test showing specific task
            self.run_command(["task", "show", task_id], "Show task details")

            # Test completing a task
            self.run_command(["task", "complete", task_id], "Mark task as complete")

            # Verify completion
            self.run_command(["task", "show", task_id], "Verify task completion")

    def test_filtering_and_search(self):
        """Test filtering and search functionality."""
        print("=" * 60)
        print("🔍 TESTING FILTERING & SEARCH")
        print("=" * 60)

        # Test status filtering
        self.run_command(["task", "list", "--status", "todo"], "Filter by TODO status")
        self.run_command(["task", "list", "--status", "done"], "Filter by DONE status")

        # Test priority filtering
        self.run_command(
            ["task", "list", "--priority", "high"], "Filter by HIGH priority"
        )
        self.run_command(
            ["task", "list", "--priority", "urgent"], "Filter by URGENT priority"
        )

        # Test category filtering
        self.run_command(
            ["task", "list", "--category", "Work"], "Filter by Work category"
        )
        self.run_command(
            ["task", "list", "--category", "Personal"], "Filter by Personal category"
        )

        # Test search
        self.run_command(
            ["task", "search", "documentation"], "Search for 'documentation'"
        )
        self.run_command(["task", "search", "bug"], "Search for 'bug'")

    def test_export_functionality(self):
        """Test data export features."""
        print("=" * 60)
        print("📤 TESTING EXPORT FUNCTIONALITY")
        print("=" * 60)

        # Test JSON export
        self.run_command(
            ["task", "export", "test_export.json", "--format", "json"], "Export to JSON"
        )

        # Test CSV export
        self.run_command(
            ["task", "export", "test_export.csv", "--format", "csv"], "Export to CSV"
        )

        # Verify files were created
        json_file = Path("test_export.json")
        csv_file = Path("test_export.csv")

        if json_file.exists():
            print("✅ JSON file created successfully")
            try:
                with open(json_file) as f:
                    data = json.load(f)
                print(f"   Contains {data.get('total_tasks', 0)} tasks")
            except Exception as e:
                print(f"❌ JSON file corrupted: {e}")
        else:
            print("❌ JSON file not created")

        if csv_file.exists():
            print("✅ CSV file created successfully")
            with open(csv_file) as f:
                lines = f.readlines()
            print(f"   Contains {len(lines) - 1} data rows")
        else:
            print("❌ CSV file not created")

    def test_error_handling(self):
        """Test error handling and edge cases."""
        print("=" * 60)
        print("🛡️ TESTING ERROR HANDLING")
        print("=" * 60)

        # Test invalid task ID
        self.run_command(
            ["task", "show", "invalid-id"], "Invalid task ID", expect_success=False
        )

        # Test invalid commands
        self.run_command(
            ["task", "invalid-command"], "Invalid command", expect_success=False
        )

        # Test invalid filters
        self.run_command(
            ["task", "list", "--status", "invalid"],
            "Invalid status filter",
            expect_success=False,
        )
        self.run_command(
            ["task", "list", "--priority", "invalid"],
            "Invalid priority filter",
            expect_success=False,
        )

    def test_performance(self):
        """Test basic performance."""
        print("=" * 60)
        print("⚡ TESTING PERFORMANCE")
        print("=" * 60)

        start_time = time.time()
        self.run_command(["task", "list"], "Performance test - list tasks")
        list_time = time.time() - start_time

        start_time = time.time()
        self.run_command(["task", "stats"], "Performance test - statistics")
        stats_time = time.time() - start_time

        print("📊 Performance Results:")
        print(f"   List command: {list_time:.2f}s")
        print(f"   Stats command: {stats_time:.2f}s")

        if list_time < 2.0 and stats_time < 2.0:
            print("✅ Performance is acceptable")
        else:
            print("⚠️ Performance may be slow")

    def cleanup(self):
        """Clean up test files."""
        test_files = ["test_export.json", "test_export.csv"]
        for file in test_files:
            if Path(file).exists():
                Path(file).unlink()
                print(f"🧹 Cleaned up {file}")

    def print_summary(self):
        """Print test summary."""
        print("=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)

        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests

        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests / total_tests) * 100:.1f}%")

        if failed_tests > 0:
            print("\n❌ Failed Tests:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"   - {result['description']}")
                    if result["error"]:
                        print(f"     Error: {result['error'][:100]}...")

    def run_all_tests(self):
        """Run the complete test suite."""
        print("🚀 STARTING COMPREHENSIVE CLI TESTING")
        print("This will test all CLI functionality automatically\n")

        try:
            self.test_basic_commands()
            self.test_task_operations()
            self.test_filtering_and_search()
            self.test_export_functionality()
            self.test_error_handling()
            self.test_performance()

        except KeyboardInterrupt:
            print("\n⚠️ Testing interrupted by user")

        finally:
            self.cleanup()
            self.print_summary()


if __name__ == "__main__":
    tester = CLITester()
    tester.run_all_tests()
