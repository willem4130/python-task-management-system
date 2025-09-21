"""Simple werkgroep functionality tests."""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from src.Python02.database.models.user import User
from src.Python02.database.models.project import Project, ProjectStatus
from src.Python02.database.models.organization import Organization
from src.Python02.database.models.werkgroep import Werkgroep
from src.Python02.database.models.category import Category
from src.Python02.database.models.task import Task, TaskPriority, TaskStatus
from src.Python02.models.schemas.werkgroep import WerkgroepCreate


@pytest_asyncio.fixture
async def test_organization(test_session: AsyncSession) -> Organization:
    """Create a test organization."""
    org = Organization(
        name="Test Organization",
        code="TEST_ORG",
        description="Test organization for werkgroep testing",
    )
    test_session.add(org)
    await test_session.commit()
    await test_session.refresh(org)
    return org


@pytest_asyncio.fixture
async def test_project(
    test_session: AsyncSession, test_organization: Organization
) -> Project:
    """Create a test project."""
    project = Project(
        name="Test Project",
        code="TEST_PROJ",
        description="Test project for werkgroep testing",
        organization_id=test_organization.id,
        status=ProjectStatus.ACTIVE,
    )
    test_session.add(project)
    await test_session.commit()
    await test_session.refresh(project)
    return project


@pytest_asyncio.fixture
async def test_user(test_session: AsyncSession, test_project: Project) -> User:
    """Create a test user."""
    user = User(
        first_name="Test",
        last_name="User",
        full_name="Test User",
        email="test@example.com",
        username="testuser",
        project_id=test_project.id,
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_werkgroep(test_session: AsyncSession, test_user: User) -> Werkgroep:
    """Create a test werkgroep."""
    werkgroep = Werkgroep(
        user_id=test_user.id,
        name="Test Werkgroep",
        code="TEST_WG",
        description="Test werkgroep for testing",
        objective="Testing werkgroep functionality",
        max_members=5,
    )
    test_session.add(werkgroep)
    await test_session.commit()
    await test_session.refresh(werkgroep)
    return werkgroep


class TestWerkgroepBasic:
    """Basic werkgroep functionality tests."""

    @pytest.mark.asyncio
    async def test_werkgroep_creation(
        self, test_session: AsyncSession, test_user: User
    ):
        """Test creating a werkgroep."""
        werkgroep = Werkgroep(
            user_id=test_user.id,
            name="New Werkgroep",
            code="NEW_WG",
            description="A new werkgroep for testing",
        )
        test_session.add(werkgroep)
        await test_session.commit()
        await test_session.refresh(werkgroep)

        assert werkgroep.id is not None
        assert werkgroep.name == "New Werkgroep"
        assert werkgroep.code == "NEW_WG"
        assert werkgroep.user_id == test_user.id
        assert werkgroep.is_active is True

    @pytest.mark.asyncio
    async def test_werkgroep_relationships(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep, test_user: User
    ):
        """Test werkgroep relationships."""
        # Test user relationship
        assert test_werkgroep.user is not None
        assert test_werkgroep.user.id == test_user.id

        # Test project property through user
        assert test_werkgroep.project is not None

    @pytest.mark.asyncio
    async def test_werkgroep_with_categories_and_tasks(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep
    ):
        """Test werkgroep with categories and tasks."""
        # Create categories for the werkgroep
        category = Category(
            name="Development",
            code="DEV_CAT_SIMPLE",
            werkgroep_id=test_werkgroep.id,
            description="Development tasks",
        )
        test_session.add(category)
        await test_session.commit()
        await test_session.refresh(category)

        # Create task for the werkgroep
        task = Task(
            title="Test Task",
            category_id=category.id,
            priority=TaskPriority.HIGH,
            status=TaskStatus.TODO,
            werkgroep_id=test_werkgroep.id,
            owner_id=test_werkgroep.user_id,
        )
        test_session.add(task)
        await test_session.commit()

        # Verify relationships by querying
        from sqlalchemy import select

        # Check categories
        cat_result = await test_session.execute(
            select(Category).where(Category.werkgroep_id == test_werkgroep.id)
        )
        categories = cat_result.scalars().all()
        assert len(categories) == 1
        assert categories[0].name == "Development"

        # Check tasks
        task_result = await test_session.execute(
            select(Task).where(Task.werkgroep_id == test_werkgroep.id)
        )
        tasks = task_result.scalars().all()
        assert len(tasks) == 1
        assert tasks[0].title == "Test Task"

    @pytest.mark.asyncio
    async def test_werkgroep_crud_operations(
        self, test_session: AsyncSession, test_user: User
    ):
        """Test werkgroep CRUD operations."""
        # Create
        werkgroep_data = WerkgroepCreate(
            user_id=test_user.id,
            name="CRUD Test Werkgroep",
            code="CRUD_WG",
            description="Testing CRUD operations",
        )
        werkgroep = Werkgroep(**werkgroep_data.model_dump())
        test_session.add(werkgroep)
        await test_session.commit()
        await test_session.refresh(werkgroep)

        werkgroep_id = werkgroep.id
        assert werkgroep.name == "CRUD Test Werkgroep"

        # Read
        from sqlalchemy import select

        result = await test_session.execute(
            select(Werkgroep).where(Werkgroep.id == werkgroep_id)
        )
        found_werkgroep = result.scalar_one_or_none()
        assert found_werkgroep is not None
        assert found_werkgroep.name == "CRUD Test Werkgroep"

        # Update
        found_werkgroep.name = "Updated CRUD Werkgroep"
        found_werkgroep.description = "Updated description"
        await test_session.commit()

        result = await test_session.execute(
            select(Werkgroep).where(Werkgroep.id == werkgroep_id)
        )
        updated_werkgroep = result.scalar_one_or_none()
        assert updated_werkgroep.name == "Updated CRUD Werkgroep"
        assert updated_werkgroep.description == "Updated description"

        # Soft Delete
        updated_werkgroep.is_active = False
        await test_session.commit()

        # Verify not in active query
        result = await test_session.execute(
            select(Werkgroep).where(Werkgroep.is_active)
        )
        active_werkgroepen = result.scalars().all()
        assert not any(wg.id == werkgroep_id for wg in active_werkgroepen)

    @pytest.mark.asyncio
    async def test_werkgroep_unique_code_constraint(
        self, test_session: AsyncSession, test_user: User
    ):
        """Test that werkgroep codes must be unique."""
        # Create first werkgroep
        werkgroep1 = Werkgroep(
            user_id=test_user.id, name="First Werkgroep", code="UNIQUE_CODE"
        )
        test_session.add(werkgroep1)
        await test_session.commit()

        # Try to create second werkgroep with same code
        werkgroep2 = Werkgroep(
            user_id=test_user.id,
            name="Second Werkgroep",
            code="UNIQUE_CODE",  # Same code
        )
        test_session.add(werkgroep2)

        # This should raise an integrity error
        with pytest.raises(Exception):  # SQLAlchemy will raise an IntegrityError
            await test_session.commit()
