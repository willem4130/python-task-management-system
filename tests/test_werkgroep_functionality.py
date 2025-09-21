"""Comprehensive tests for werkgroep functionality."""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from src.Python02.database.models.user import User
from src.Python02.database.models.project import Project, ProjectStatus
from src.Python02.database.models.organization import Organization
from src.Python02.database.models.werkgroep import Werkgroep
from src.Python02.database.models.category import Category
from src.Python02.database.models.task import Task, TaskPriority, TaskStatus
from src.Python02.models.schemas.werkgroep import WerkgroepCreate, WerkgroepUpdate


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
async def test_lead_user(test_session: AsyncSession, test_project: Project) -> User:
    """Create a test lead user."""
    user = User(
        first_name="Lead",
        last_name="User",
        full_name="Lead User",
        email="lead@example.com",
        username="leaduser",
        project_id=test_project.id,
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def sample_werkgroep_data(test_user: User) -> Dict[str, Any]:
    """Sample werkgroep data for testing."""
    return {
        "user_id": test_user.id,
        "name": "Test Werkgroep",
        "code": "TEST_WG",
        "description": "This is a test werkgroep",
        "objective": "Testing werkgroep functionality",
        "max_members": 10,
    }


@pytest_asyncio.fixture
async def test_werkgroep(
    test_session: AsyncSession, test_user: User, test_lead_user: User
) -> Werkgroep:
    """Create a test werkgroep."""
    werkgroep = Werkgroep(
        user_id=test_user.id,
        name="Test Werkgroep",
        code="TEST_WG",
        description="Test werkgroep for testing",
        lead_id=test_lead_user.id,
        objective="Testing werkgroep functionality",
        max_members=5,
    )
    test_session.add(werkgroep)
    await test_session.commit()
    await test_session.refresh(werkgroep)
    return werkgroep


class TestWerkgroepModel:
    """Test the Werkgroep SQLAlchemy model."""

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
        assert werkgroep.created_at is not None
        assert werkgroep.updated_at is not None

    @pytest.mark.asyncio
    async def test_werkgroep_relationships(
        self,
        test_session: AsyncSession,
        test_werkgroep: Werkgroep,
        test_user: User,
        test_lead_user: User,
    ):
        """Test werkgroep relationships."""
        # Test user relationship
        assert test_werkgroep.user is not None
        assert test_werkgroep.user.id == test_user.id
        assert test_werkgroep.user.full_name == "Test User"

        # Test lead relationship
        assert test_werkgroep.lead is not None
        assert test_werkgroep.lead.id == test_lead_user.id
        assert test_werkgroep.lead.full_name == "Lead User"

        # Test project property through user
        assert test_werkgroep.project is not None
        assert test_werkgroep.project.name == "Test Project"

    @pytest.mark.asyncio
    async def test_werkgroep_with_categories(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep
    ):
        """Test werkgroep with categories."""
        # Create categories for the werkgroep
        category1 = Category(
            name="Development",
            code="DEV_CAT",
            werkgroep_id=test_werkgroep.id,
            description="Development tasks",
        )
        category2 = Category(
            name="Testing",
            code="TEST_CAT",
            werkgroep_id=test_werkgroep.id,
            description="Testing tasks",
        )

        test_session.add_all([category1, category2])
        await test_session.commit()

        # Manually load categories using a query to avoid lazy loading issues
        from sqlalchemy import select

        result = await test_session.execute(
            select(Category).where(Category.werkgroep_id == test_werkgroep.id)
        )
        categories = result.scalars().all()

        assert len(categories) == 2
        assert any(cat.name == "Development" for cat in categories)
        assert any(cat.name == "Testing" for cat in categories)

    @pytest.mark.asyncio
    async def test_werkgroep_with_tasks(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep
    ):
        """Test werkgroep with tasks."""
        # First create categories for the tasks
        category1 = Category(
            name="Testing",
            code="TASK_TEST_CAT",
            werkgroep_id=test_werkgroep.id,
            description="Testing tasks",
        )
        category2 = Category(
            name="Development",
            code="TASK_DEV_CAT",
            werkgroep_id=test_werkgroep.id,
            description="Development tasks",
        )
        test_session.add_all([category1, category2])
        await test_session.commit()
        await test_session.refresh(category1)
        await test_session.refresh(category2)

        # Create tasks for the werkgroep
        task1 = Task(
            title="Test Task 1",
            category_id=category1.id,
            priority=TaskPriority.HIGH,
            status=TaskStatus.TODO,
            werkgroep_id=test_werkgroep.id,
            owner_id=test_werkgroep.user_id,
        )
        task2 = Task(
            title="Test Task 2",
            category_id=category2.id,
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.IN_PROGRESS,
            werkgroep_id=test_werkgroep.id,
            owner_id=test_werkgroep.user_id,
        )

        test_session.add_all([task1, task2])
        await test_session.commit()

        # Manually load tasks using a query to avoid lazy loading issues
        from sqlalchemy import select

        result = await test_session.execute(
            select(Task).where(Task.werkgroep_id == test_werkgroep.id)
        )
        tasks = result.scalars().all()

        assert len(tasks) == 2
        assert any(task.title == "Test Task 1" for task in tasks)
        assert any(task.title == "Test Task 2" for task in tasks)


class TestWerkgroepDatabaseOperations:
    """Test the Werkgroep database operations directly."""

    @pytest.mark.asyncio
    async def test_query_empty_werkgroepen(self, test_session: AsyncSession):
        """Test querying werkgroepen when none exist."""
        from sqlalchemy import select

        result = await test_session.execute(
            select(Werkgroep).where(Werkgroep.is_active)
        )
        werkgroepen = result.scalars().all()
        assert len(werkgroepen) == 0

    @pytest.mark.asyncio
    async def test_create_werkgroep_via_model(
        self, test_session: AsyncSession, test_user: User
    ):
        """Test creating a werkgroep via the model."""
        werkgroep_data = WerkgroepCreate(
            user_id=test_user.id,
            name="Created Werkgroep",
            code="CREATED_WG",
            description="A werkgroep created for testing",
            objective="Testing werkgroep creation",
            max_members=10,
        )

        werkgroep = Werkgroep(**werkgroep_data.model_dump())
        test_session.add(werkgroep)
        await test_session.commit()
        await test_session.refresh(werkgroep)

        assert werkgroep.id is not None
        assert werkgroep.name == "Created Werkgroep"
        assert werkgroep.code == "CREATED_WG"
        assert werkgroep.user_id == test_user.id
        assert werkgroep.is_active is True

    @pytest.mark.asyncio
    async def test_get_werkgroep_by_id(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep
    ):
        """Test getting a specific werkgroep by ID."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get(f"/api/werkgroepen/{test_werkgroep.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_werkgroep.id
        assert data["name"] == test_werkgroep.name
        assert data["code"] == test_werkgroep.code

    @pytest.mark.asyncio
    async def test_get_werkgroep_not_found(self, test_session: AsyncSession):
        """Test getting a non-existent werkgroep."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/werkgroepen/non-existent-id")

        assert response.status_code == 404
        assert "Werkgroep not found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_update_werkgroep(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep
    ):
        """Test updating a werkgroep."""
        update_data = {
            "name": "Updated Werkgroep",
            "description": "Updated description",
            "max_members": 15,
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.put(
                f"/api/werkgroepen/{test_werkgroep.id}", json=update_data
            )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Werkgroep"
        assert data["description"] == "Updated description"
        assert data["max_members"] == 15
        assert data["code"] == test_werkgroep.code  # Should remain unchanged

    @pytest.mark.asyncio
    async def test_update_werkgroep_not_found(self, test_session: AsyncSession):
        """Test updating a non-existent werkgroep."""
        update_data = {"name": "Updated Name"}

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.put(
                "/api/werkgroepen/non-existent-id", json=update_data
            )

        assert response.status_code == 404
        assert "Werkgroep not found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_delete_werkgroep(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep
    ):
        """Test soft deleting a werkgroep."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.delete(f"/api/werkgroepen/{test_werkgroep.id}")

        assert response.status_code == 204

        # Verify it's soft deleted (not visible in active werkgroepen)
        response = await client.get("/api/werkgroepen/")
        werkgroepen = response.json()
        assert not any(wg["id"] == test_werkgroep.id for wg in werkgroepen)

    @pytest.mark.asyncio
    async def test_delete_werkgroep_not_found(self, test_session: AsyncSession):
        """Test deleting a non-existent werkgroep."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.delete("/api/werkgroepen/non-existent-id")

        assert response.status_code == 404
        assert "Werkgroep not found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_get_werkgroepen_filtered_by_user(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep, test_user: User
    ):
        """Test getting werkgroepen filtered by user ID."""
        # Create another user and werkgroep
        other_user = User(
            first_name="Other",
            last_name="User",
            full_name="Other User",
            email="other@example.com",
            username="otheruser",
            project_id=test_user.project_id,
        )
        test_session.add(other_user)
        await test_session.commit()
        await test_session.refresh(other_user)

        other_werkgroep = Werkgroep(
            user_id=other_user.id, name="Other Werkgroep", code="OTHER_WG"
        )
        test_session.add(other_werkgroep)
        await test_session.commit()

        async with AsyncClient(app=app, base_url="http://test") as client:
            # Get werkgroepen for specific user
            response = await client.get(f"/api/werkgroepen/?user_id={test_user.id}")

        assert response.status_code == 200
        werkgroepen = response.json()
        assert len(werkgroepen) == 1
        assert werkgroepen[0]["id"] == test_werkgroep.id
        assert werkgroepen[0]["user_id"] == test_user.id


class TestWerkgroepValidation:
    """Test werkgroep data validation."""

    @pytest.mark.asyncio
    async def test_create_werkgroep_missing_required_fields(
        self, test_session: AsyncSession
    ):
        """Test creating werkgroep with missing required fields."""
        invalid_data = {
            "name": "Test Werkgroep"
            # Missing user_id and code
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/werkgroepen/", json=invalid_data)

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_create_werkgroep_invalid_user_id(self, test_session: AsyncSession):
        """Test creating werkgroep with invalid user_id."""
        invalid_data = {
            "user_id": "invalid-user-id",
            "name": "Test Werkgroep",
            "code": "TEST_WG",
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/werkgroepen/", json=invalid_data)

        # This might fail during database insert if foreign key constraint exists
        # The exact response depends on how the API handles FK violations
        assert response.status_code in [400, 422, 500]

    @pytest.mark.asyncio
    async def test_create_werkgroep_duplicate_code(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep, test_user: User
    ):
        """Test creating werkgroep with duplicate code."""
        duplicate_data = {
            "user_id": test_user.id,
            "name": "Duplicate Code Werkgroep",
            "code": test_werkgroep.code,  # Same code as existing werkgroep
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/werkgroepen/", json=duplicate_data)

        # Should fail due to unique constraint on code
        assert response.status_code in [400, 500]


class TestWerkgroepIntegration:
    """Integration tests for werkgroep functionality."""

    @pytest.mark.asyncio
    async def test_werkgroep_cascade_deletion(
        self, test_session: AsyncSession, test_werkgroep: Werkgroep
    ):
        """Test that deleting a werkgroep cascades to related entities."""
        # Create related entities
        category = Category(
            name="Test Category", code="CASCADE_CAT", werkgroep_id=test_werkgroep.id
        )
        test_session.add(category)
        await test_session.commit()
        await test_session.refresh(category)

        task = Task(
            title="Test Task",
            category_id=category.id,
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.TODO,
            werkgroep_id=test_werkgroep.id,
            owner_id=test_werkgroep.user_id,
        )

        test_session.add(task)
        await test_session.commit()

        # Delete the werkgroep
        await test_session.delete(test_werkgroep)
        await test_session.commit()

        # Verify related entities are also deleted (due to cascade)
        from sqlalchemy import select

        category_result = await test_session.execute(
            select(Category).where(Category.werkgroep_id == test_werkgroep.id)
        )
        assert category_result.scalar_one_or_none() is None

        task_result = await test_session.execute(
            select(Task).where(Task.werkgroep_id == test_werkgroep.id)
        )
        assert task_result.scalar_one_or_none() is None

    @pytest.mark.asyncio
    async def test_full_werkgroep_workflow(
        self, test_session: AsyncSession, test_user: User, test_lead_user: User
    ):
        """Test complete werkgroep workflow from creation to deletion."""
        # 1. Create werkgroep
        werkgroep_data = {
            "user_id": test_user.id,
            "name": "Workflow Test Werkgroep",
            "code": "WORKFLOW_WG",
            "description": "Testing full workflow",
            "lead_id": test_lead_user.id,
            "objective": "Complete workflow testing",
            "max_members": 8,
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            # Create
            response = await client.post("/api/werkgroepen/", json=werkgroep_data)
            assert response.status_code == 201
            werkgroep_id = response.json()["id"]

            # Read
            response = await client.get(f"/api/werkgroepen/{werkgroep_id}")
            assert response.status_code == 200
            assert response.json()["name"] == "Workflow Test Werkgroep"

            # Update
            update_data = {"name": "Updated Workflow Test", "max_members": 12}
            response = await client.put(
                f"/api/werkgroepen/{werkgroep_id}", json=update_data
            )
            assert response.status_code == 200
            assert response.json()["name"] == "Updated Workflow Test"
            assert response.json()["max_members"] == 12

            # List (should include our werkgroep)
            response = await client.get("/api/werkgroepen/")
            assert response.status_code == 200
            werkgroepen = response.json()
            assert any(wg["id"] == werkgroep_id for wg in werkgroepen)

            # Delete
            response = await client.delete(f"/api/werkgroepen/{werkgroep_id}")
            assert response.status_code == 204

            # Verify it's gone from active list
            response = await client.get("/api/werkgroepen/")
            werkgroepen = response.json()
            assert not any(wg["id"] == werkgroep_id for wg in werkgroepen)
