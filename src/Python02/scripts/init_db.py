"""Initialize database with hierarchical structure."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from Python02.database.session import db_manager  # noqa: E402
from Python02.database.base import Base  # noqa: E402
from Python02.database.models import (  # noqa: E402
    Organization,
    Project,
    Werkgroep,
    Category,
    Department,
    User,
)


async def init_database():
    """Initialize database with all tables."""
    async with db_manager.engine.begin() as conn:
        # Drop all tables
        await conn.run_sync(Base.metadata.drop_all)
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)

    print("✅ Database initialized successfully!")

    # Create sample data
    async with db_manager.async_session_maker() as session:
        # Create departments
        dept_it = Department(
            name="Information Technology",
            code="IT",
            description="IT Department",
        )
        dept_hr = Department(
            name="Human Resources",
            code="HR",
            description="HR Department",
        )
        session.add_all([dept_it, dept_hr])

        # Create users
        user1 = User(
            username="john.doe",
            email="john.doe@example.com",
            first_name="John",
            last_name="Doe",
            full_name="John Doe",
            job_title="Senior Developer",
            department=dept_it,
        )
        user2 = User(
            username="jane.smith",
            email="jane.smith@example.com",
            first_name="Jane",
            last_name="Smith",
            full_name="Jane Smith",
            job_title="Project Manager",
            department=dept_it,
        )
        session.add_all([user1, user2])

        # Create categories
        cat_dev = Category(
            name="Development",
            code="DEV",
            description="Development tasks",
            color="#3B82F6",  # Blue
            icon="fa-code",
            sort_order=1,
        )
        cat_bug = Category(
            name="Bug Fix",
            code="BUG",
            description="Bug fixing tasks",
            color="#EF4444",  # Red
            icon="fa-bug",
            sort_order=2,
        )
        cat_doc = Category(
            name="Documentation",
            code="DOC",
            description="Documentation tasks",
            color="#10B981",  # Green
            icon="fa-book",
            sort_order=3,
        )
        cat_meeting = Category(
            name="Meeting",
            code="MEET",
            description="Meeting related tasks",
            color="#F59E0B",  # Amber
            icon="fa-users",
            sort_order=4,
        )
        session.add_all([cat_dev, cat_bug, cat_doc, cat_meeting])

        # Create organization
        org = Organization(
            name="TechCorp International",
            code="TECH",
            description="Leading technology company",
            website="https://techcorp.example.com",
            email="info@techcorp.example.com",
        )
        session.add(org)

        # Create projects
        proj1 = Project(
            organization=org,
            name="Task Management System",
            code="TMS",
            description="Internal task management platform",
            status="active",
            budget=50000.0,
        )
        proj2 = Project(
            organization=org,
            name="Customer Portal",
            code="CP",
            description="Customer self-service portal",
            status="planning",
            budget=75000.0,
        )
        session.add_all([proj1, proj2])

        # Create werkgroepen
        werk1 = Werkgroep(
            project=proj1,
            name="Backend Development",
            code="TMS-BACK",
            description="API and database development",
            lead=user2,
            objective="Build robust backend services",
            max_members=5,
        )
        werk2 = Werkgroep(
            project=proj1,
            name="Frontend Development",
            code="TMS-FRONT",
            description="User interface development",
            lead=user2,
            objective="Create intuitive user interface",
            max_members=4,
        )
        werk3 = Werkgroep(
            project=proj2,
            name="Requirements Analysis",
            code="CP-REQ",
            description="Gather and analyze customer requirements",
            lead=user2,
            objective="Define comprehensive requirements",
            max_members=3,
        )
        session.add_all([werk1, werk2, werk3])

        await session.commit()

    print("✅ Sample data created successfully!")
    print("\n📊 Database Structure:")
    print("  Organization: TechCorp International")
    print("  ├── Project: Task Management System")
    print("  │   ├── Werkgroep: Backend Development")
    print("  │   └── Werkgroep: Frontend Development")
    print("  └── Project: Customer Portal")
    print("      └── Werkgroep: Requirements Analysis")
    print("\n👥 Users: john.doe, jane.smith")
    print("📁 Categories: Development, Bug Fix, Documentation, Meeting")
    print("🏢 Departments: IT, HR")


if __name__ == "__main__":
    asyncio.run(init_database())
