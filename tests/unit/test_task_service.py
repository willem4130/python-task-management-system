"""Unit tests for the TaskService."""

import pytest
import json
import csv
from datetime import datetime, timedelta, UTC
from pathlib import Path
from unittest.mock import patch

from src.Python02.database.models.task import Task, TaskPriority, TaskStatus
from src.Python02.models.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from src.Python02.services.task_service import (
    TaskService,
    TaskValidationError,
    TaskStatistics,
)


class TestTaskService:
    """Test cases for TaskService."""

    @pytest.mark.asyncio
    async def test_create_task_success(
        self, task_service: TaskService, sample_task_data: TaskCreate, test_session
    ):
        """Test successful task creation."""
        task_response = await task_service.create_task(sample_task_data)

        assert isinstance(task_response, TaskResponse)
        assert task_response.title == sample_task_data.title
        assert task_response.category == sample_task_data.category
        assert task_response.priority == sample_task_data.priority
        assert task_response.status == TaskStatus.TODO

    @pytest.mark.asyncio
    async def test_create_task_validation_error_empty_title(
        self, task_service: TaskService
    ):
        """Test task creation with empty title raises validation error."""
        from pydantic import ValidationError

        # Pydantic validation happens at model creation, not service level
        with pytest.raises(ValidationError) as exc_info:
            TaskCreate(title="", category="test")

        assert "string_too_short" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_create_task_validation_error_empty_category(
        self, task_service: TaskService
    ):
        """Test task creation with empty category raises validation error."""
        from pydantic import ValidationError

        # Pydantic validation happens at model creation, not service level
        with pytest.raises(ValidationError) as exc_info:
            TaskCreate(title="Test Task", category="")

        assert "string_too_short" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_create_task_validation_error_past_due_date(
        self, task_service: TaskService
    ):
        """Test task creation with past due date raises validation error."""
        past_date = datetime.now(UTC) - timedelta(days=1)
        invalid_data = TaskCreate(
            title="Test Task", category="test", due_date=past_date
        )

        with pytest.raises(TaskValidationError) as exc_info:
            await task_service.create_task(invalid_data)

        assert "past" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_create_task_validation_error_too_many_tags(
        self, task_service: TaskService
    ):
        """Test task creation with too many tags raises validation error."""
        too_many_tags = [f"tag{i}" for i in range(11)]  # More than 10 tags
        invalid_data = TaskCreate(
            title="Test Task", category="test", tags=too_many_tags
        )

        with pytest.raises(TaskValidationError) as exc_info:
            await task_service.create_task(invalid_data)

        assert "maximum 10 tags" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_create_task_validation_error_title_too_long(
        self, task_service: TaskService
    ):
        """Test task creation with title too long raises validation error."""
        from pydantic import ValidationError

        long_title = "A" * 256  # Exceeds 255 character limit

        # Pydantic validation happens at model creation, not service level
        with pytest.raises(ValidationError) as exc_info:
            TaskCreate(title=long_title, category="test")

        assert "string_too_long" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_get_task_existing(
        self, task_service: TaskService, sample_task: Task
    ):
        """Test getting an existing task."""
        task_response = await task_service.get_task(sample_task.id)

        assert task_response is not None
        assert isinstance(task_response, TaskResponse)
        assert task_response.id == sample_task.id
        assert task_response.title == sample_task.title

    @pytest.mark.asyncio
    async def test_get_task_non_existing(self, task_service: TaskService):
        """Test getting a non-existing task."""
        task_response = await task_service.get_task("non-existing-id")

        assert task_response is None

    @pytest.mark.asyncio
    async def test_update_task_success(
        self, task_service: TaskService, sample_task: Task, test_session
    ):
        """Test successful task update."""
        update_data = TaskUpdate(title="Updated Title", priority=TaskPriority.HIGH)

        updated_task = await task_service.update_task(sample_task.id, update_data)

        assert updated_task is not None
        assert updated_task.title == "Updated Title"
        assert updated_task.priority == TaskPriority.HIGH

    @pytest.mark.asyncio
    async def test_update_task_validation_error(
        self, task_service: TaskService, sample_task: Task
    ):
        """Test task update with validation error."""
        past_date = datetime.now(UTC) - timedelta(days=1)
        invalid_update = TaskUpdate(due_date=past_date)

        with pytest.raises(TaskValidationError):
            await task_service.update_task(sample_task.id, invalid_update)

    @pytest.mark.asyncio
    async def test_update_task_non_existing(self, task_service: TaskService):
        """Test updating non-existing task."""
        update_data = TaskUpdate(title="New Title")
        result = await task_service.update_task("non-existing-id", update_data)

        assert result is None

    @pytest.mark.asyncio
    async def test_delete_task_existing(
        self, task_service: TaskService, sample_task: Task, test_session
    ):
        """Test deleting an existing task."""
        result = await task_service.delete_task(sample_task.id)

        assert result is True

    @pytest.mark.asyncio
    async def test_delete_task_non_existing(self, task_service: TaskService):
        """Test deleting non-existing task."""
        result = await task_service.delete_task("non-existing-id")

        assert result is False

    @pytest.mark.asyncio
    async def test_get_overdue_tasks(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test getting overdue tasks."""
        overdue_tasks = await task_service.get_overdue_tasks()

        assert isinstance(overdue_tasks, list)
        for task in overdue_tasks:
            assert isinstance(task, TaskResponse)
            assert task.due_date is not None
            # Handle timezone-aware comparison
            now = datetime.now(UTC)
            due_date = task.due_date
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=UTC)
            assert due_date < now
            assert task.status not in [TaskStatus.DONE, TaskStatus.CANCELLED]

    @pytest.mark.asyncio
    async def test_get_due_soon_tasks(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test getting tasks due soon."""
        due_soon_tasks = await task_service.get_due_soon_tasks(days=7)

        assert isinstance(due_soon_tasks, list)
        now = datetime.now(UTC)
        future_limit = now + timedelta(days=7)

        for task in due_soon_tasks:
            assert isinstance(task, TaskResponse)
            if task.due_date:
                # Handle timezone-aware comparison
                due_date = task.due_date
                if due_date.tzinfo is None:
                    due_date = due_date.replace(tzinfo=UTC)
                assert now <= due_date <= future_limit

    @pytest.mark.asyncio
    async def test_get_tasks_by_category(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test getting tasks by category."""
        work_tasks = await task_service.get_tasks_by_category("work")

        assert isinstance(work_tasks, list)
        for task in work_tasks:
            assert isinstance(task, TaskResponse)
            assert task.category == "work"

    @pytest.mark.asyncio
    async def test_get_tasks_by_priority(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test getting tasks by priority."""
        high_priority_tasks = await task_service.get_tasks_by_priority(
            TaskPriority.HIGH
        )

        assert isinstance(high_priority_tasks, list)
        for task in high_priority_tasks:
            assert isinstance(task, TaskResponse)
            assert task.priority == TaskPriority.HIGH

    @pytest.mark.asyncio
    async def test_get_tasks_by_status(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test getting tasks by status."""
        todo_tasks = await task_service.get_tasks_by_status(TaskStatus.TODO)

        assert isinstance(todo_tasks, list)
        for task in todo_tasks:
            assert isinstance(task, TaskResponse)
            assert task.status == TaskStatus.TODO

    @pytest.mark.asyncio
    async def test_search_tasks(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test searching tasks."""
        search_results = await task_service.search_tasks("Task")

        assert isinstance(search_results, list)
        for task in search_results:
            assert isinstance(task, TaskResponse)

    @pytest.mark.asyncio
    async def test_mark_task_completed(
        self, task_service: TaskService, sample_task: Task, test_session
    ):
        """Test marking task as completed."""
        completed_task = await task_service.mark_task_completed(sample_task.id)

        assert completed_task is not None
        assert completed_task.status == TaskStatus.DONE
        assert completed_task.completed_at is not None

    @pytest.mark.asyncio
    async def test_mark_task_completed_non_existing(self, task_service: TaskService):
        """Test marking non-existing task as completed."""
        result = await task_service.mark_task_completed("non-existing-id")

        assert result is None

    @pytest.mark.asyncio
    async def test_bulk_update_status(
        self, task_service: TaskService, multiple_tasks: list[Task], test_session
    ):
        """Test bulk status update."""
        task_ids = [task.id for task in multiple_tasks[:3]]
        updated_count = await task_service.bulk_update_status(
            task_ids, TaskStatus.IN_PROGRESS
        )

        assert updated_count == 3

    @pytest.mark.asyncio
    async def test_bulk_update_status_with_invalid_ids(
        self, task_service: TaskService, multiple_tasks: list[Task], test_session
    ):
        """Test bulk status update with some invalid IDs."""
        valid_ids = [task.id for task in multiple_tasks[:2]]
        invalid_ids = ["invalid-id-1", "invalid-id-2"]
        all_ids = valid_ids + invalid_ids

        updated_count = await task_service.bulk_update_status(all_ids, TaskStatus.DONE)

        assert updated_count == 2  # Only valid IDs should be updated

    @pytest.mark.asyncio
    async def test_bulk_update_priority(
        self, task_service: TaskService, multiple_tasks: list[Task], test_session
    ):
        """Test bulk priority update."""
        task_ids = [task.id for task in multiple_tasks[:2]]
        updated_count = await task_service.bulk_update_priority(
            task_ids, TaskPriority.URGENT
        )

        assert updated_count == 2

    @pytest.mark.asyncio
    async def test_bulk_delete_tasks(
        self, task_service: TaskService, multiple_tasks: list[Task], test_session
    ):
        """Test bulk task deletion."""
        task_ids = [task.id for task in multiple_tasks[:2]]
        deleted_count = await task_service.bulk_delete_tasks(task_ids)

        assert deleted_count == 2

    @pytest.mark.asyncio
    async def test_calculate_priority_score(self, task_service: TaskService):
        """Test priority score calculation."""
        # Test base scores
        assert task_service.calculate_priority_score(TaskPriority.LOW) == 1
        assert task_service.calculate_priority_score(TaskPriority.MEDIUM) == 2
        assert task_service.calculate_priority_score(TaskPriority.HIGH) == 3
        assert task_service.calculate_priority_score(TaskPriority.URGENT) == 4

        # Test with due dates
        today = datetime.now(UTC)
        tomorrow = today + timedelta(days=1)
        three_days = today + timedelta(days=3)
        next_week = today + timedelta(days=7)

        # Due today/overdue should boost score by 2
        score_urgent_today = task_service.calculate_priority_score(
            TaskPriority.URGENT, today
        )
        assert score_urgent_today == 6  # 4 + 2

        # Due tomorrow (<=1 day) should also boost score by 2
        score_high_tomorrow = task_service.calculate_priority_score(
            TaskPriority.HIGH, tomorrow
        )
        assert score_high_tomorrow == 5  # 3 + 2

        # Due within 3 days should boost score by 1
        score_medium_soon = task_service.calculate_priority_score(
            TaskPriority.MEDIUM, three_days
        )
        assert score_medium_soon == 3  # 2 + 1

        # Due later should not boost score
        score_medium_later = task_service.calculate_priority_score(
            TaskPriority.MEDIUM, next_week
        )
        assert score_medium_later == 2  # 2 + 0

    @pytest.mark.asyncio
    async def test_get_task_statistics(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test getting task statistics."""
        stats = await task_service.get_task_statistics()

        assert isinstance(stats, TaskStatistics)
        assert stats.total_tasks > 0
        assert isinstance(stats.by_status, dict)
        assert isinstance(stats.by_priority, dict)
        assert isinstance(stats.by_category, dict)
        assert 0 <= stats.completion_rate <= 100
        assert stats.avg_completion_time_days >= 0

    @pytest.mark.asyncio
    async def test_task_statistics_to_dict(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test converting task statistics to dictionary."""
        stats = await task_service.get_task_statistics()
        stats_dict = stats.to_dict()

        assert isinstance(stats_dict, dict)
        assert "total_tasks" in stats_dict
        assert "completed_tasks" in stats_dict
        assert "completion_rate" in stats_dict
        assert "by_status" in stats_dict
        assert "by_priority" in stats_dict
        assert "by_category" in stats_dict

    @pytest.mark.asyncio
    async def test_export_tasks_to_json(
        self, task_service: TaskService, multiple_tasks: list[Task], temp_file: str
    ):
        """Test exporting tasks to JSON."""
        success = await task_service.export_tasks_to_json(
            temp_file, include_completed=True
        )

        assert success is True
        assert Path(temp_file).exists()

        # Verify JSON content
        with open(temp_file, "r") as f:
            data = json.load(f)

        assert "export_timestamp" in data
        assert "total_tasks" in data
        assert "tasks" in data
        assert isinstance(data["tasks"], list)
        assert data["total_tasks"] == len(data["tasks"])

    @pytest.mark.asyncio
    async def test_export_tasks_to_json_exclude_completed(
        self, task_service: TaskService, multiple_tasks: list[Task], temp_file: str
    ):
        """Test exporting tasks to JSON excluding completed ones."""
        success = await task_service.export_tasks_to_json(
            temp_file, include_completed=False
        )

        assert success is True

        with open(temp_file, "r") as f:
            data = json.load(f)

        # Verify no completed tasks in export
        for task in data["tasks"]:
            assert task["status"] != "done"

    @pytest.mark.asyncio
    async def test_export_tasks_to_csv(
        self, task_service: TaskService, multiple_tasks: list[Task], temp_csv_file: str
    ):
        """Test exporting tasks to CSV."""
        success = await task_service.export_tasks_to_csv(
            temp_csv_file, include_completed=True
        )

        assert success is True
        assert Path(temp_csv_file).exists()

        # Verify CSV content
        with open(temp_csv_file, "r") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) > 0

        # Check expected columns
        expected_columns = [
            "id",
            "title",
            "description",
            "category",
            "tags",
            "priority",
            "status",
            "due_date",
            "completed_at",
            "created_at",
            "updated_at",
        ]
        for column in expected_columns:
            assert column in reader.fieldnames

    @pytest.mark.asyncio
    async def test_export_tasks_to_csv_exclude_completed(
        self, task_service: TaskService, multiple_tasks: list[Task], temp_csv_file: str
    ):
        """Test exporting tasks to CSV excluding completed ones."""
        success = await task_service.export_tasks_to_csv(
            temp_csv_file, include_completed=False
        )

        assert success is True

        with open(temp_csv_file, "r") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        # Verify no completed tasks in export
        for row in rows:
            assert row["status"] != "done"

    @pytest.mark.asyncio
    async def test_get_upcoming_reminders(
        self, task_service: TaskService, multiple_tasks: list[Task]
    ):
        """Test getting upcoming reminders."""
        reminders = await task_service.get_upcoming_reminders(days_ahead=7)

        assert isinstance(reminders, list)

        now = datetime.now(UTC)
        future_limit = now + timedelta(days=7)

        for reminder in reminders:
            assert isinstance(reminder, dict)
            assert "task_id" in reminder
            assert "title" in reminder
            assert "urgency_level" in reminder
            assert "days_until_due" in reminder
            # Handle timezone-aware comparison
            due_date = reminder["due_date"]
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=UTC)
            assert due_date <= future_limit

    @pytest.mark.asyncio
    async def test_calculate_urgency_level(self, task_service: TaskService):
        """Test urgency level calculation."""
        # Test overdue
        urgency = task_service._calculate_urgency_level(-1, TaskPriority.HIGH)
        assert urgency == "OVERDUE"

        # Test due today
        urgency = task_service._calculate_urgency_level(0, TaskPriority.MEDIUM)
        assert urgency == "DUE_TODAY"

        # Test due within 1 day with high priority
        urgency = task_service._calculate_urgency_level(1, TaskPriority.HIGH)
        assert urgency == "URGENT"

        # Test due within 1 day with low priority
        urgency = task_service._calculate_urgency_level(1, TaskPriority.LOW)
        assert urgency == "HIGH"

        # Test due within 3 days with urgent priority
        urgency = task_service._calculate_urgency_level(3, TaskPriority.URGENT)
        assert urgency == "HIGH"

        # Test due within 3 days with medium priority
        urgency = task_service._calculate_urgency_level(3, TaskPriority.MEDIUM)
        assert urgency == "MEDIUM"

        # Test due later with urgent priority
        urgency = task_service._calculate_urgency_level(7, TaskPriority.URGENT)
        assert urgency == "MEDIUM"

        # Test due later with low priority
        urgency = task_service._calculate_urgency_level(7, TaskPriority.LOW)
        assert urgency == "LOW"

    @pytest.mark.asyncio
    async def test_validate_task_data_update_type(self, task_service: TaskService):
        """Test validating task update data."""
        # Valid update should not raise exception
        valid_update = TaskUpdate(title="Valid Title", priority=TaskPriority.HIGH)
        task_service.validate_task_data(valid_update)  # Should not raise

        # Invalid due date should raise exception
        invalid_update = TaskUpdate(due_date=datetime.now(UTC) - timedelta(days=1))
        with pytest.raises(TaskValidationError):
            task_service.validate_task_data(invalid_update)

    @pytest.mark.asyncio
    async def test_export_failure_handling(self, task_service: TaskService):
        """Test export failure handling with invalid path."""
        # Try to export to invalid path
        invalid_path = "/invalid/path/that/does/not/exist/tasks.json"

        success = await task_service.export_tasks_to_json(invalid_path)
        assert success is False

        success = await task_service.export_tasks_to_csv(invalid_path)
        assert success is False

    def test_task_validation_edge_cases(self, task_service: TaskService):
        """Test edge cases in task validation."""
        # Test with None values
        task_data = TaskUpdate(title=None, description=None)
        task_service.validate_task_data(task_data)  # Should not raise

        # Test with empty strings
        task_data = TaskUpdate(title="", description="")
        task_service.validate_task_data(task_data)  # Should not raise for update

        # Test with whitespace-only title for creation
        create_data = TaskCreate(title="   ", category="test")
        with pytest.raises(TaskValidationError):
            task_service.validate_task_data(create_data)

    @pytest.mark.asyncio
    async def test_service_with_repository_exceptions(
        self, task_service: TaskService, sample_task_data: TaskCreate
    ):
        """Test service behavior when repository raises exceptions."""
        # Mock repository to raise exception
        with patch.object(
            task_service.repository,
            "create_task",
            side_effect=Exception("Database error"),
        ):
            with pytest.raises(Exception):
                await task_service.create_task(sample_task_data)

    @pytest.mark.asyncio
    async def test_empty_database_scenarios(self, task_service: TaskService):
        """Test service methods with empty database."""
        # These should all return empty results, not errors
        overdue_tasks = await task_service.get_overdue_tasks()
        assert overdue_tasks == []

        due_soon_tasks = await task_service.get_due_soon_tasks()
        assert due_soon_tasks == []

        search_results = await task_service.search_tasks("anything")
        assert search_results == []

        stats = await task_service.get_task_statistics()
        assert stats.total_tasks == 0
        assert stats.completed_tasks == 0

        reminders = await task_service.get_upcoming_reminders()
        assert reminders == []
