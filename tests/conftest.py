"""Test configuration and fixtures for the task management system."""

import asyncio
import pytest
import pytest_asyncio
from datetime import datetime, timedelta, UTC
from typing import AsyncGenerator
import tempfile
import os

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from src.Python02.database.base import Base
from src.Python02.database.models.task import Task, TaskPriority, TaskStatus
from src.Python02.models.schemas.task import TaskCreate, TaskUpdate
from src.Python02.repositories.task_repository import TaskRepository
from src.Python02.services.task_service import TaskService

# Import all models to ensure they're registered
from src.Python02.database.models import user  # noqa: F401
from src.Python02.database.models import category  # noqa: F401
from src.Python02.database.models import department  # noqa: F401
from src.Python02.database.models import organization  # noqa: F401
from src.Python02.database.models import project  # noqa: F401
from src.Python02.database.models import werkgroep  # noqa: F401


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def test_engine():
    """Create a test database engine using in-memory SQLite."""
    # Use in-memory SQLite for fast, isolated tests
    test_db_url = "sqlite+aiosqlite:///:memory:"

    engine = create_async_engine(
        test_db_url,
        echo=False,  # Set to True for SQL debugging
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Cleanup
    await engine.dispose()


@pytest_asyncio.fixture
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    async_session_maker = async_sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.rollback()
            await session.close()


@pytest_asyncio.fixture
async def task_repository(test_session: AsyncSession) -> TaskRepository:
    """Create a TaskRepository instance with test session."""
    return TaskRepository(test_session)


@pytest_asyncio.fixture
async def task_service(test_session: AsyncSession) -> TaskService:
    """Create a TaskService instance with test session."""
    return TaskService(test_session)


@pytest.fixture
def sample_task_data() -> TaskCreate:
    """Sample task data for testing."""
    return TaskCreate(
        title="Test Task",
        description="This is a test task",
        category="testing",
        tags=["test", "sample"],
        priority=TaskPriority.MEDIUM,
        due_date=datetime.now(UTC) + timedelta(days=7),
    )


@pytest.fixture
def sample_task_data_minimal() -> TaskCreate:
    """Minimal task data for testing required fields only."""
    return TaskCreate(
        title="Minimal Task",
        category="minimal",
    )


@pytest.fixture
def sample_task_update() -> TaskUpdate:
    """Sample task update data."""
    return TaskUpdate(
        title="Updated Task",
        description="Updated description",
        priority=TaskPriority.HIGH,
        status=TaskStatus.IN_PROGRESS,
    )


@pytest_asyncio.fixture
async def sample_task(test_session: AsyncSession, sample_task_data: TaskCreate) -> Task:
    """Create a sample task in the database."""
    repository = TaskRepository(test_session)
    task = await repository.create_task(sample_task_data)
    await test_session.commit()
    return task


@pytest_asyncio.fixture
async def multiple_tasks(test_session: AsyncSession) -> list[Task]:
    """Create multiple tasks for testing."""
    repository = TaskRepository(test_session)

    tasks_data = [
        TaskCreate(
            title="High Priority Task",
            category="work",
            priority=TaskPriority.HIGH,
            status=TaskStatus.TODO,
            due_date=datetime.now(UTC) + timedelta(days=1),
        ),
        TaskCreate(
            title="Medium Priority Task",
            category="personal",
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.IN_PROGRESS,
            due_date=datetime.now(UTC) + timedelta(days=3),
        ),
        TaskCreate(
            title="Low Priority Task",
            category="hobby",
            priority=TaskPriority.LOW,
            status=TaskStatus.TODO,
            tags=["fun", "weekend"],
        ),
        TaskCreate(
            title="Completed Task",
            category="work",
            priority=TaskPriority.URGENT,
            status=TaskStatus.DONE,
            due_date=datetime.now(UTC) - timedelta(days=1),
        ),
        TaskCreate(
            title="Overdue Task",
            category="urgent",
            priority=TaskPriority.URGENT,
            status=TaskStatus.TODO,
            due_date=datetime.now(UTC) - timedelta(days=2),
        ),
    ]

    tasks = []
    for task_data in tasks_data:
        task = await repository.create_task(task_data)
        tasks.append(task)

    await test_session.commit()
    return tasks


@pytest.fixture
def temp_file():
    """Create a temporary file for export testing."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
        temp_path = f.name

    yield temp_path

    # Cleanup
    try:
        os.unlink(temp_path)
    except FileNotFoundError:
        pass


@pytest.fixture
def temp_csv_file():
    """Create a temporary CSV file for export testing."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".csv") as f:
        temp_path = f.name

    yield temp_path

    # Cleanup
    try:
        os.unlink(temp_path)
    except FileNotFoundError:
        pass


# Task status fixtures for parameterized tests
@pytest.fixture(params=list(TaskStatus))
def task_status(request):
    """Parameterized fixture for all task statuses."""
    return request.param


@pytest.fixture(params=list(TaskPriority))
def task_priority(request):
    """Parameterized fixture for all task priorities."""
    return request.param


# Date fixtures
@pytest.fixture
def past_date() -> datetime:
    """A date in the past."""
    return datetime.now(UTC) - timedelta(days=5)


@pytest.fixture
def future_date() -> datetime:
    """A date in the future."""
    return datetime.now(UTC) + timedelta(days=5)


@pytest.fixture
def today() -> datetime:
    """Today's date."""
    return datetime.now(UTC)


# Mock data generators
def create_task_data(
    title: str = "Test Task",
    category: str = "test",
    priority: TaskPriority = TaskPriority.MEDIUM,
    status: TaskStatus = TaskStatus.TODO,
    due_date: datetime | None = None,
    tags: list[str] | None = None,
    description: str | None = None,
) -> TaskCreate:
    """Factory function to create TaskCreate instances."""
    return TaskCreate(
        title=title,
        description=description,
        category=category,
        tags=tags or [],
        priority=priority,
        due_date=due_date,
    )


def create_task_update(
    title: str | None = None,
    category: str | None = None,
    priority: TaskPriority | None = None,
    status: TaskStatus | None = None,
    due_date: datetime | None = None,
    tags: list[str] | None = None,
    description: str | None = None,
) -> TaskUpdate:
    """Factory function to create TaskUpdate instances."""
    return TaskUpdate(
        title=title,
        description=description,
        category=category,
        tags=tags,
        priority=priority,
        status=status,
        due_date=due_date,
    )
