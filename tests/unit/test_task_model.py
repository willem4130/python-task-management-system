"""Unit tests for the Task model."""

import pytest
from datetime import datetime, timedelta, UTC
from uuid import uuid4

from src.Python02.database.models.task import Task, TaskPriority, TaskStatus


class TestTaskModel:
    """Test cases for the Task model."""

    def test_task_creation_with_all_fields(self):
        """Test creating a task with all fields."""
        now = datetime.now(UTC)
        due_date = now + timedelta(days=7)
        completed_at = now + timedelta(days=3)

        task = Task(
            id=str(uuid4()),
            title="Test Task",
            description="This is a test task",
            category="testing",
            tags=["test", "unit"],
            priority=TaskPriority.HIGH,
            status=TaskStatus.IN_PROGRESS,
            due_date=due_date,
            completed_at=completed_at,
            created_at=now,
            updated_at=now,
        )

        assert task.title == "Test Task"
        assert task.description == "This is a test task"
        assert task.category == "testing"
        assert task.tags == ["test", "unit"]
        assert task.priority == TaskPriority.HIGH
        assert task.status == TaskStatus.IN_PROGRESS
        assert task.due_date == due_date
        assert task.completed_at == completed_at
        assert task.created_at == now
        assert task.updated_at == now

    def test_task_creation_with_minimal_fields(self):
        """Test creating a task with only required fields."""
        task = Task(
            title="Minimal Task",
            category="minimal",
            priority=TaskPriority.MEDIUM,
        )

        assert task.title == "Minimal Task"
        assert task.category == "minimal"
        assert task.priority == TaskPriority.MEDIUM
        # Note: status defaults are set by the database, not the model directly
        assert task.description is None
        # Tags default is set by the database column default, not model
        assert task.due_date is None
        assert task.completed_at is None

    def test_task_priority_enum_values(self):
        """Test TaskPriority enum values."""
        assert TaskPriority.LOW.value == "low"
        assert TaskPriority.MEDIUM.value == "medium"
        assert TaskPriority.HIGH.value == "high"
        assert TaskPriority.URGENT.value == "urgent"

    def test_task_status_enum_values(self):
        """Test TaskStatus enum values."""
        assert TaskStatus.TODO.value == "todo"
        assert TaskStatus.IN_PROGRESS.value == "in_progress"
        assert TaskStatus.DONE.value == "done"
        assert TaskStatus.CANCELLED.value == "cancelled"

    def test_mark_completed_method(self):
        """Test the mark_completed method."""
        task = Task(
            title="Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.IN_PROGRESS,
        )

        # Initially not completed
        assert task.status != TaskStatus.DONE
        assert task.completed_at is None

        # Mark as completed
        task.mark_completed()

        assert task.status == TaskStatus.DONE
        assert task.completed_at is not None
        assert isinstance(task.completed_at, datetime)

    def test_mark_cancelled_method(self):
        """Test the mark_cancelled method."""
        task = Task(
            title="Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.IN_PROGRESS,
        )

        # Initially not cancelled
        assert task.status != TaskStatus.CANCELLED
        assert task.completed_at is None

        # Mark as cancelled
        task.mark_cancelled()

        assert task.status == TaskStatus.CANCELLED
        assert task.completed_at is not None
        assert isinstance(task.completed_at, datetime)

    def test_is_completed_property(self):
        """Test the is_completed property."""
        task = Task(
            title="Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
        )

        # Initially not completed
        assert not task.is_completed

        # Mark as done
        task.status = TaskStatus.DONE
        assert task.is_completed

        # Mark as cancelled
        task.status = TaskStatus.CANCELLED
        assert task.is_completed

        # Mark as in progress
        task.status = TaskStatus.IN_PROGRESS
        assert not task.is_completed

        # Mark as todo
        task.status = TaskStatus.TODO
        assert not task.is_completed

    def test_to_dict_method(self):
        """Test the to_dict method."""
        now = datetime.now(UTC)
        task_id = str(uuid4())

        task = Task(
            id=task_id,
            title="Test Task",
            description="Test description",
            category="test",
            tags=["unit", "test"],
            priority=TaskPriority.HIGH,
            status=TaskStatus.TODO,
            due_date=now + timedelta(days=1),
            created_at=now,
            updated_at=now,
        )

        task_dict = task.to_dict()

        assert isinstance(task_dict, dict)
        assert task_dict["id"] == task_id
        assert task_dict["title"] == "Test Task"
        assert task_dict["description"] == "Test description"
        assert task_dict["category"] == "test"
        assert task_dict["tags"] == ["unit", "test"]
        assert task_dict["priority"] == TaskPriority.HIGH
        assert task_dict["status"] == TaskStatus.TODO
        assert task_dict["created_at"] == now
        assert task_dict["updated_at"] == now

    def test_task_repr_method(self):
        """Test the __repr__ method."""
        task_id = str(uuid4())
        task = Task(
            id=task_id,
            title="Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.TODO,
        )

        repr_str = repr(task)
        assert task_id in repr_str
        assert "Test Task" in repr_str
        assert "todo" in repr_str
        assert "Task(" in repr_str

    def test_task_with_empty_tags(self):
        """Test task with empty tags list."""
        task = Task(
            title="Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
            tags=[],
        )

        assert task.tags == []

    def test_task_with_long_title(self):
        """Test task with maximum length title."""
        long_title = "A" * 255  # Maximum allowed length
        task = Task(
            title=long_title,
            category="test",
            priority=TaskPriority.MEDIUM,
        )

        assert task.title == long_title
        assert len(task.title) == 255

    def test_task_with_multiple_tags(self):
        """Test task with multiple tags."""
        tags = ["tag1", "tag2", "tag3", "urgent", "work"]
        task = Task(
            title="Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
            tags=tags,
        )

        assert task.tags == tags
        assert len(task.tags) == 5

    def test_task_priority_comparison(self):
        """Test that priority enum values can be compared."""
        assert TaskPriority.LOW != TaskPriority.HIGH
        assert TaskPriority.URGENT != TaskPriority.MEDIUM

    def test_task_status_comparison(self):
        """Test that status enum values can be compared."""
        assert TaskStatus.TODO != TaskStatus.DONE
        assert TaskStatus.IN_PROGRESS != TaskStatus.CANCELLED

    def test_task_due_date_in_past(self):
        """Test task with due date in the past."""
        past_date = datetime.now(UTC) - timedelta(days=5)
        task = Task(
            title="Overdue Task",
            category="test",
            priority=TaskPriority.URGENT,
            due_date=past_date,
        )

        assert task.due_date == past_date
        assert task.due_date < datetime.now(UTC)

    def test_task_due_date_in_future(self):
        """Test task with due date in the future."""
        future_date = datetime.now(UTC) + timedelta(days=5)
        task = Task(
            title="Future Task",
            category="test",
            priority=TaskPriority.MEDIUM,
            due_date=future_date,
        )

        assert task.due_date == future_date
        assert task.due_date > datetime.now(UTC)

    def test_task_category_variations(self):
        """Test task with different category values."""
        categories = ["work", "personal", "hobby", "urgent", "shopping"]

        for category in categories:
            task = Task(
                title=f"Task for {category}",
                category=category,
                priority=TaskPriority.MEDIUM,
            )
            assert task.category == category

    @pytest.mark.parametrize("priority", list(TaskPriority))
    def test_task_with_all_priorities(self, priority):
        """Test task creation with each priority level."""
        task = Task(
            title="Priority Test Task",
            category="test",
            priority=priority,
        )

        assert task.priority == priority

    @pytest.mark.parametrize("status", list(TaskStatus))
    def test_task_with_all_statuses(self, status):
        """Test task creation with each status."""
        task = Task(
            title="Status Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
            status=status,
        )

        assert task.status == status

    def test_task_completed_at_auto_set(self):
        """Test that completed_at is automatically set when marking complete."""
        task = Task(
            title="Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
        )

        before_completion = datetime.now(UTC)
        task.mark_completed()
        after_completion = datetime.now(UTC)

        assert task.completed_at is not None
        assert before_completion <= task.completed_at <= after_completion

    def test_task_completed_at_auto_set_cancelled(self):
        """Test that completed_at is automatically set when marking cancelled."""
        task = Task(
            title="Test Task",
            category="test",
            priority=TaskPriority.MEDIUM,
        )

        before_cancellation = datetime.now(UTC)
        task.mark_cancelled()
        after_cancellation = datetime.now(UTC)

        assert task.completed_at is not None
        assert before_cancellation <= task.completed_at <= after_cancellation

    def test_task_id_uniqueness(self):
        """Test that task IDs are unique when explicitly set."""
        from uuid import uuid4

        id1 = str(uuid4())
        id2 = str(uuid4())

        task1 = Task(
            id=id1,
            title="Task 1",
            category="test",
            priority=TaskPriority.MEDIUM,
        )
        task2 = Task(
            id=id2,
            title="Task 2",
            category="test",
            priority=TaskPriority.MEDIUM,
        )

        # IDs should be different
        assert task1.id != task2.id
        assert task1.id == id1
        assert task2.id == id2
