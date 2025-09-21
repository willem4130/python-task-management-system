#!/usr/bin/env python3
"""
Performance Testing with Large Datasets
Tests CLI performance with 1000+ tasks
"""

import asyncio
import time
import sys
import subprocess
from pathlib import Path
from datetime import datetime, timedelta, UTC
import random


class PerformanceTester:
    def __init__(self):
        self.base_cmd = ["uv", "run", "python", "src/Python02/main.py"]
        self.task_ids = []

    async def create_large_dataset(self, num_tasks=1000):
        """Create a large dataset for performance testing."""
        print(f"🏗️ Creating {num_tasks} tasks for performance testing...")

        sys.path.insert(0, str(Path(__file__).parent))
        from src.Python02.database.session import db_manager
        from src.Python02.services.task_service import TaskService
        from src.Python02.models.schemas.task import TaskCreate
        from src.Python02.database.models.task import TaskPriority

        categories = [
            "Work",
            "Personal",
            "Development",
            "Research",
            "Planning",
            "Testing",
            "Documentation",
            "Maintenance",
        ]
        priorities = list(TaskPriority)

        # Generate task templates
        task_templates = [
            ("Complete project {}", "Finish the {} project deliverables"),
            ("Review {} documentation", "Thoroughly review and update {} docs"),
            ("Fix {} bug", "Resolve critical issue in {} system"),
            ("Implement {} feature", "Add new {} functionality"),
            ("Test {} component", "Comprehensive testing of {} module"),
            ("Deploy {} update", "Release {} version to production"),
            ("Optimize {} performance", "Improve {} speed and efficiency"),
            ("Refactor {} code", "Clean up and improve {} codebase"),
        ]

        async for session in db_manager.get_session():
            service = TaskService(session)

            print("⏳ Creating tasks in batches...")
            created_count = 0

            for i in range(num_tasks):
                template = random.choice(task_templates)
                category = random.choice(categories)

                title = template[0].format(category.lower())
                description = template[1].format(category.lower())

                task_data = TaskCreate(
                    title=title,
                    description=description,
                    category=category,
                    priority=random.choice(priorities),
                    due_date=datetime.now(UTC) + timedelta(days=random.randint(1, 365)),
                    tags=[f"tag{random.randint(1, 10)}", f"batch{i // 100}"],
                )

                try:
                    task = await service.create_task(task_data)
                    self.task_ids.append(task.id)
                    created_count += 1

                    # Progress indicator
                    if created_count % 100 == 0:
                        print(f"   ✅ Created {created_count}/{num_tasks} tasks")

                except Exception as e:
                    print(f"   ❌ Failed to create task {i}: {e}")

            # Mark some tasks as completed
            print("📝 Marking some tasks as completed...")
            completed_count = 0
            for i in range(0, min(200, len(self.task_ids)), 5):
                try:
                    await service.mark_task_completed(self.task_ids[i])
                    completed_count += 1
                except Exception:
                    pass

            print(f"✅ Created {created_count} tasks, {completed_count} completed")
            return created_count

    def time_command(self, args, description):
        """Time a CLI command execution."""
        print(f"⏱️ {description}")
        cmd = self.base_cmd + args

        start_time = time.time()
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            end_time = time.time()

            duration = end_time - start_time
            success = result.returncode == 0

            status = "✅" if success else "❌"
            print(f"   {status} {duration:.2f}s")

            if not success and result.stderr:
                print(f"   Error: {result.stderr[:100]}")

            return duration, success

        except subprocess.TimeoutExpired:
            print("   ❌ TIMEOUT (>30s)")
            return 30.0, False

    def test_performance_suite(self):
        """Run comprehensive performance tests."""
        print("⚡ PERFORMANCE TEST SUITE")
        print("=" * 50)

        tests = [
            (["task", "list"], "List all tasks"),
            (["task", "list", "--limit", "50"], "List first 50 tasks"),
            (["task", "stats"], "Calculate statistics"),
            (["task", "list", "--status", "todo"], "Filter by status"),
            (["task", "list", "--priority", "high"], "Filter by priority"),
            (["task", "list", "--category", "Work"], "Filter by category"),
            (["task", "search", "project"], "Search tasks"),
            (
                ["task", "export", "--format", "json", "--output", "perf_test"],
                "Export to JSON",
            ),
        ]

        results = []
        for args, description in tests:
            duration, success = self.time_command(args, description)
            results.append((description, duration, success))

        return results

    def analyze_results(self, results, dataset_size):
        """Analyze performance results."""
        print("\n📊 PERFORMANCE ANALYSIS")
        print("=" * 50)
        print(f"Dataset Size: {dataset_size:,} tasks")
        print()

        total_time = sum(r[1] for r in results)
        successful = sum(1 for r in results if r[2])

        print("Results by Operation:")
        for description, duration, success in results:
            status = "✅" if success else "❌"
            print(f"  {status} {description:.<30} {duration:.2f}s")

        print("\nSummary:")
        print(f"  Total Operations: {len(results)}")
        print(f"  Successful: {successful}/{len(results)}")
        print(f"  Total Time: {total_time:.2f}s")
        print(f"  Average Time: {total_time / len(results):.2f}s")

        # Performance benchmarks
        slow_operations = [r for r in results if r[1] > 2.0 and r[2]]
        if slow_operations:
            print("\n⚠️ Slow Operations (>2s):")
            for description, duration, _ in slow_operations:
                print(f"    {description}: {duration:.2f}s")
        else:
            print("\n✅ All operations completed in <2s")

        # Calculate tasks per second for list operation
        list_result = next((r for r in results if "List all tasks" in r[0]), None)
        if list_result and list_result[2]:
            tasks_per_second = dataset_size / list_result[1]
            print(
                f"\n🚀 Performance: {tasks_per_second:.0f} tasks/second (list operation)"
            )

    async def cleanup_dataset(self):
        """Clean up the test dataset."""
        print("\n🧹 Cleaning up test dataset...")

        sys.path.insert(0, str(Path(__file__).parent))
        from src.Python02.database.session import db_manager
        from src.Python02.services.task_service import TaskService

        try:
            async for session in db_manager.get_session():
                service = TaskService(session)
                deleted_count = await service.bulk_delete_tasks(self.task_ids)
                print(f"✅ Deleted {deleted_count} test tasks")
        except Exception as e:
            print(f"❌ Cleanup failed: {e}")

    async def run_performance_test(self, num_tasks=1000):
        """Run the complete performance test suite."""
        print("🚀 LARGE DATASET PERFORMANCE TESTING")
        print(f"Testing with {num_tasks:,} tasks")
        print("=" * 60)

        try:
            # Create dataset
            created_count = await self.create_large_dataset(num_tasks)

            if created_count < num_tasks * 0.9:  # Allow 10% failure
                print(f"⚠️ Warning: Only created {created_count}/{num_tasks} tasks")

            # Run performance tests
            print(f"\n⚡ Testing CLI performance with {created_count:,} tasks...")
            results = self.test_performance_suite()

            # Analyze results
            self.analyze_results(results, created_count)

            # Clean up export files
            for file in Path(".").glob("perf_test_*.json"):
                file.unlink()

        except KeyboardInterrupt:
            print("\n⚠️ Test interrupted by user")
        except Exception as e:
            print(f"\n❌ Test failed: {e}")
        finally:
            # Cleanup
            await self.cleanup_dataset()


async def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Performance test the Task Management CLI"
    )
    parser.add_argument(
        "--tasks",
        type=int,
        default=1000,
        help="Number of tasks to create (default: 1000)",
    )
    parser.add_argument(
        "--quick", action="store_true", help="Quick test with 100 tasks"
    )

    args = parser.parse_args()

    num_tasks = 100 if args.quick else args.tasks

    tester = PerformanceTester()
    await tester.run_performance_test(num_tasks)


if __name__ == "__main__":
    asyncio.run(main())
