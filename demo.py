#!/usr/bin/env python3
"""
Interactive Demo - Shows off the CLI with sample data
"""

import subprocess
import sys
from pathlib import Path


def run_demo_cmd(args, description, pause=True):
    """Run a demo command with nice formatting."""
    cmd = ["uv", "run", "python", "src/Python02/main.py"] + args

    print(f"\n🎬 {description}")
    print(f"💻 {' '.join(cmd)}")
    input("   Press Enter to run...")

    try:
        subprocess.run(cmd, timeout=30)
        if pause:
            input("   Press Enter to continue...")
    except KeyboardInterrupt:
        print("\n⚠️ Demo interrupted")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {e}")


def create_sample_data():
    """Create sample tasks for demo."""
    print("🎭 Creating sample tasks for demonstration...")

    # We'll need to create tasks using the database directly since CLI add is interactive
    import asyncio

    async def setup_demo_data():
        sys.path.insert(0, str(Path(__file__).parent))
        from src.Python02.database.session import db_manager
        from src.Python02.services.task_service import TaskService
        from src.Python02.models.schemas.task import TaskCreate
        from src.Python02.database.models.task import TaskPriority
        from datetime import datetime, timedelta, UTC

        tasks = [
            TaskCreate(
                title="🚀 Launch new product feature",
                description="Deploy the authentication system to production",
                category="Work",
                priority=TaskPriority.URGENT,
                due_date=datetime.now(UTC) + timedelta(days=2),
                tags=["deployment", "urgent", "product"],
            ),
            TaskCreate(
                title="📚 Read Python best practices book",
                description="Improve coding skills with Clean Code principles",
                category="Learning",
                priority=TaskPriority.MEDIUM,
                due_date=datetime.now(UTC) + timedelta(days=14),
                tags=["self-improvement", "python"],
            ),
            TaskCreate(
                title="🛒 Buy ingredients for dinner party",
                description="Shop for tomorrow's dinner with friends",
                category="Personal",
                priority=TaskPriority.HIGH,
                due_date=datetime.now(UTC) + timedelta(days=1),
                tags=["shopping", "social"],
            ),
            TaskCreate(
                title="🐛 Fix critical database bug",
                description="Memory leak in connection pooling",
                category="Development",
                priority=TaskPriority.URGENT,
                due_date=datetime.now(UTC) + timedelta(hours=6),
                tags=["bug", "critical", "database"],
            ),
            TaskCreate(
                title="🎯 Plan Q1 goals",
                description="Set objectives for next quarter",
                category="Planning",
                priority=TaskPriority.MEDIUM,
                due_date=datetime.now(UTC) + timedelta(days=7),
                tags=["planning", "goals"],
            ),
        ]

        async for session in db_manager.get_session():
            service = TaskService(session)
            task_ids = []
            for task_data in tasks:
                task = await service.create_task(task_data)
                task_ids.append(task.id)

            # Mark one task as completed
            await service.mark_task_completed(task_ids[1])
            print(f"✅ Created {len(tasks)} sample tasks")
            return task_ids

    return asyncio.run(setup_demo_data())


def main():
    print("🎭 TASK MANAGEMENT SYSTEM - INTERACTIVE DEMO")
    print("=" * 60)
    print("This demo will show off all the CLI features with sample data!")
    print("=" * 60)

    try:
        # Setup demo data
        task_ids = create_sample_data()

        # Demo sequence
        run_demo_cmd(["status"], "1. Check application status")

        run_demo_cmd(["task", "list"], "2. View all tasks (beautiful table)")

        run_demo_cmd(["task", "stats"], "3. View comprehensive statistics")

        run_demo_cmd(["task", "show", task_ids[0]], "4. Show detailed task view")

        run_demo_cmd(
            ["task", "list", "--priority", "urgent"], "5. Filter by URGENT priority"
        )

        run_demo_cmd(["task", "list", "--status", "done"], "6. Filter by DONE status")

        run_demo_cmd(["task", "search", "bug"], "7. Search for 'bug'")

        run_demo_cmd(
            ["task", "export", "demo_export.json", "--format", "json"],
            "8. Export to JSON",
        )

        # Show exported file
        if Path("demo_export.json").exists():
            print("\n📄 Exported JSON file contents:")
            with open("demo_export.json") as f:
                content = f.read()[:500]
                print(content + "..." if len(content) > 500 else content)

        print("\n🎉 DEMO COMPLETE!")
        print("✨ The Task Management System is fully functional!")

        # Cleanup
        if Path("demo_export.json").exists():
            Path("demo_export.json").unlink()
            print("🧹 Cleaned up demo files")

    except KeyboardInterrupt:
        print("\n👋 Demo cancelled by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")


if __name__ == "__main__":
    main()
