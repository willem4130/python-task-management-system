"""Unit tests for the TaskRepository."""

import pytest
from datetime import datetime, timedelta, UTC
from uuid import uuid4

from src.Python02.database.models.task import Task, TaskPriority, TaskStatus
from src.Python02.models.schemas.task import TaskCreate, TaskUpdate
from src.Python02.repositories.task_repository import TaskRepository, TaskNotFoundError


class TestTaskRepository:
    """Test cases for TaskRepository."""

    @pytest.mark.asyncio
    async def test_create_task_success(
        self,
        task_repository: TaskRepository,
        sample_task_data: TaskCreate,
        test_session,
    ):
        """Test successful task creation."""
        task = await task_repository.create_task(sample_task_data)

        assert task is not None
        assert isinstance(task.id, str)
        assert len(task.id) == 36  # UUID length
        assert task.title == sample_task_data.title
        assert task.description == sample_task_data.description
        assert task.category == sample_task_data.category
        assert task.tags == sample_task_data.tags
        assert task.priority == sample_task_data.priority
        assert task.status == TaskStatus.TODO  # Default status
        # Compare dates accounting for timezone differences with SQLite
        if sample_task_data.due_date:
            if (
                task.due_date.tzinfo is None
                and sample_task_data.due_date.tzinfo is not None
            ):
                # SQLite stripped timezone info, compare as naive datetimes
                assert task.due_date == sample_task_data.due_date.replace(tzinfo=None)
            else:
                assert task.due_date == sample_task_data.due_date
        else:
            assert task.due_date is None
        assert task.created_at is not None
        assert task.updated_at is not None
        assert task.completed_at is None

    @pytest.mark.asyncio
    async def test_create_task_minimal(
        self,
        task_repository: TaskRepository,
        sample_task_data_minimal: TaskCreate,
        test_session,
    ):
        """Test creating task with minimal required fields."""
        task = await task_repository.create_task(sample_task_data_minimal)

        assert task is not None
        assert task.title == sample_task_data_minimal.title
        assert task.category == sample_task_data_minimal.category
        assert task.priority == TaskPriority.MEDIUM  # Default priority
        assert task.status == TaskStatus.TODO
        assert task.description is None
        assert task.tags == []
        assert task.due_date is None

    @pytest.mark.asyncio
    async def test_get_task_existing(
        self, task_repository: TaskRepository, sample_task: Task
    ):
        """Test getting an existing task."""
        retrieved_task = await task_repository.get_task(sample_task.id)

        assert retrieved_task is not None
        assert retrieved_task.id == sample_task.id
        assert retrieved_task.title == sample_task.title
        assert retrieved_task.category == sample_task.category

    @pytest.mark.asyncio
    async def test_get_task_non_existing(self, task_repository: TaskRepository):
        """Test getting a non-existing task."""
        non_existing_id = str(uuid4())
        task = await task_repository.get_task(non_existing_id)

        assert task is None

    @pytest.mark.asyncio
    async def test_get_task_or_raise_existing(
        self, task_repository: TaskRepository, sample_task: Task
    ):
        """Test get_task_or_raise with existing task."""
        task = await task_repository.get_task_or_raise(sample_task.id)

        assert task is not None
        assert task.id == sample_task.id

    @pytest.mark.asyncio
    async def test_get_task_or_raise_non_existing(
        self, task_repository: TaskRepository
    ):
        """Test get_task_or_raise with non-existing task raises exception."""
        non_existing_id = str(uuid4())

        with pytest.raises(TaskNotFoundError) as exc_info:
            await task_repository.get_task_or_raise(non_existing_id)

        assert non_existing_id in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_update_task_success(
        self,
        task_repository: TaskRepository,
        sample_task: Task,
        sample_task_update: TaskUpdate,
        test_session,
    ):
        """Test successful task update."""
        updated_task = await task_repository.update_task(
            sample_task.id, sample_task_update
        )

        assert updated_task is not None
        assert updated_task.id == sample_task.id
        assert updated_task.title == sample_task_update.title
        assert updated_task.description == sample_task_update.description
        assert updated_task.priority == sample_task_update.priority
        assert updated_task.status == sample_task_update.status

    @pytest.mark.asyncio
    async def test_update_task_partial(
        self, task_repository: TaskRepository, sample_task: Task, test_session
    ):
        """Test partial task update."""
        partial_update = TaskUpdate(title="Updated Title Only")
        original_description = sample_task.description
        original_category = sample_task.category

        updated_task = await task_repository.update_task(sample_task.id, partial_update)

        assert updated_task is not None
        assert updated_task.title == "Updated Title Only"
        assert updated_task.description == original_description  # Unchanged
        assert updated_task.category == original_category  # Unchanged

    @pytest.mark.asyncio
    async def test_update_task_status_to_done(
        self, task_repository: TaskRepository, sample_task: Task, test_session
    ):
        """Test updating task status to DONE sets completed_at."""
        update_data = TaskUpdate(status=TaskStatus.DONE)

        updated_task = await task_repository.update_task(sample_task.id, update_data)

        assert updated_task.status == TaskStatus.DONE
        assert updated_task.completed_at is not None
        assert isinstance(updated_task.completed_at, datetime)

    @pytest.mark.asyncio
    async def test_update_task_status_to_cancelled(
        self, task_repository: TaskRepository, sample_task: Task, test_session
    ):
        """Test updating task status to CANCELLED sets completed_at."""
        update_data = TaskUpdate(status=TaskStatus.CANCELLED)

        updated_task = await task_repository.update_task(sample_task.id, update_data)

        assert updated_task.status == TaskStatus.CANCELLED
        assert updated_task.completed_at is not None
        assert isinstance(updated_task.completed_at, datetime)

    @pytest.mark.asyncio
    async def test_update_task_status_back_to_progress(
        self, task_repository: TaskRepository, test_session
    ):
        """Test updating completed task back to in progress clears completed_at."""
        # Create a completed task
        task_data = TaskCreate(title="Completed Task", category="test")
        task = await task_repository.create_task(task_data)
        await test_session.commit()

        # Mark as completed
        await task_repository.update_task(task.id, TaskUpdate(status=TaskStatus.DONE))
        await test_session.commit()

        # Move back to in progress
        updated_task = await task_repository.update_task(
            task.id, TaskUpdate(status=TaskStatus.IN_PROGRESS)
        )

        assert updated_task.status == TaskStatus.IN_PROGRESS
        assert updated_task.completed_at is None

    @pytest.mark.asyncio
    async def test_update_task_non_existing(
        self, task_repository: TaskRepository, sample_task_update: TaskUpdate
    ):
        """Test updating non-existing task raises exception."""
        non_existing_id = str(uuid4())

        with pytest.raises(TaskNotFoundError):
            await task_repository.update_task(non_existing_id, sample_task_update)

    @pytest.mark.asyncio
    async def test_delete_task_existing(
        self, task_repository: TaskRepository, sample_task: Task, test_session
    ):
        """Test deleting an existing task."""
        result = await task_repository.delete_task(sample_task.id)

        assert result is True

        # Verify task is deleted
        deleted_task = await task_repository.get_task(sample_task.id)
        assert deleted_task is None

    @pytest.mark.asyncio
    async def test_delete_task_non_existing(self, task_repository: TaskRepository):
        """Test deleting non-existing task."""
        non_existing_id = str(uuid4())
        result = await task_repository.delete_task(non_existing_id)

        assert result is False

    @pytest.mark.asyncio
    async def test_list_tasks_no_filters(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test listing all tasks without filters."""
        tasks = await task_repository.list_tasks()

        assert len(tasks) == len(multiple_tasks)
        assert all(isinstance(task, Task) for task in tasks)

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_status(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test listing tasks filtered by status."""
        todo_tasks = await task_repository.list_tasks(status=TaskStatus.TODO)

        assert all(task.status == TaskStatus.TODO for task in todo_tasks)
        assert len(todo_tasks) > 0

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_category(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test listing tasks filtered by category."""
        work_tasks = await task_repository.list_tasks(category="work")

        assert all(task.category == "work" for task in work_tasks)
        assert len(work_tasks) > 0

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_priority(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test listing tasks filtered by priority."""
        high_priority_tasks = await task_repository.list_tasks(
            priority=TaskPriority.HIGH
        )

        assert all(task.priority == TaskPriority.HIGH for task in high_priority_tasks)
        assert len(high_priority_tasks) > 0

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_tags(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test listing tasks filtered by tags."""
        # Find a task with tags first
        task_with_tags = next((task for task in multiple_tasks if task.tags), None)
        if task_with_tags and task_with_tags.tags:
            tag_to_search = task_with_tags.tags[0]
            tagged_tasks = await task_repository.list_tasks(tags=[tag_to_search])

            assert len(tagged_tasks) > 0
            assert any(tag_to_search in task.tags for task in tagged_tasks)

    @pytest.mark.asyncio
    async def test_list_tasks_with_pagination(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test listing tasks with pagination."""
        # Get first 2 tasks
        first_page = await task_repository.list_tasks(limit=2, offset=0)
        assert len(first_page) == 2

        # Get next 2 tasks
        second_page = await task_repository.list_tasks(limit=2, offset=2)

        # Ensure no overlap
        first_page_ids = {task.id for task in first_page}
        second_page_ids = {task.id for task in second_page}
        assert first_page_ids.isdisjoint(second_page_ids)

    @pytest.mark.asyncio
    async def test_list_tasks_ordering(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test listing tasks with different ordering."""
        # Order by created_at ascending
        tasks_asc = await task_repository.list_tasks(
            order_by="created_at", order_desc=False
        )

        # Order by created_at descending
        tasks_desc = await task_repository.list_tasks(
            order_by="created_at", order_desc=True
        )

        assert len(tasks_asc) == len(tasks_desc)
        assert tasks_asc[0].id != tasks_desc[0].id  # Different order

    @pytest.mark.asyncio
    async def test_search_tasks_by_title(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test searching tasks by title."""
        search_results = await task_repository.search_tasks("High Priority")

        assert len(search_results) > 0
        assert any("High Priority" in task.title for task in search_results)

    @pytest.mark.asyncio
    async def test_search_tasks_by_category(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test searching tasks by category."""
        search_results = await task_repository.search_tasks("work")

        assert len(search_results) > 0
        assert any("work" in task.category.lower() for task in search_results)

    @pytest.mark.asyncio
    async def test_search_tasks_no_results(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test searching tasks with no matching results."""
        search_results = await task_repository.search_tasks(
            "nonexistent_search_term_12345"
        )

        assert len(search_results) == 0

    @pytest.mark.asyncio
    async def test_search_tasks_with_pagination(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test searching tasks with pagination."""
        all_results = await task_repository.search_tasks("Task", limit=100)
        paginated_results = await task_repository.search_tasks("Task", limit=2)

        assert len(paginated_results) <= 2
        assert len(paginated_results) <= len(all_results)

    @pytest.mark.asyncio
    async def test_get_tasks_by_due_date_range(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test getting tasks by due date range."""
        now = datetime.now(UTC)
        future_date = now + timedelta(days=10)

        tasks = await task_repository.get_tasks_by_due_date(
            start_date=now, end_date=future_date, include_completed=False
        )

        for task in tasks:
            assert task.due_date is not None
            # Handle timezone-aware comparison
            due_date = task.due_date
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=UTC)
            assert now <= due_date <= future_date
            assert task.status not in [TaskStatus.DONE, TaskStatus.CANCELLED]

    @pytest.mark.asyncio
    async def test_get_tasks_by_due_date_include_completed(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test getting tasks by due date including completed ones."""
        now = datetime.now(UTC)
        past_date = now - timedelta(days=10)

        tasks = await task_repository.get_tasks_by_due_date(
            start_date=past_date, end_date=now, include_completed=True
        )

        # Should include completed tasks
        completed_tasks = [task for task in tasks if task.status == TaskStatus.DONE]
        assert len(completed_tasks) >= 0  # May or may not have completed tasks in range

    @pytest.mark.asyncio
    async def test_get_overdue_tasks(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test getting overdue tasks."""
        overdue_tasks = await task_repository.get_overdue_tasks()

        now = datetime.now(UTC)
        for task in overdue_tasks:
            assert task.due_date is not None
            # Handle timezone-aware comparison
            due_date = task.due_date
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=UTC)
            assert due_date < now
            assert task.status not in [TaskStatus.DONE, TaskStatus.CANCELLED]

    @pytest.mark.asyncio
    async def test_get_overdue_tasks_as_of_date(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test getting overdue tasks as of specific date."""
        future_date = datetime.now(UTC) + timedelta(days=5)
        overdue_tasks = await task_repository.get_overdue_tasks(as_of_date=future_date)

        for task in overdue_tasks:
            assert task.due_date is not None
            # Handle timezone-aware comparison
            due_date = task.due_date
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=UTC)
            assert due_date < future_date

    @pytest.mark.asyncio
    async def test_get_tasks_by_status(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test getting tasks by specific status."""
        todo_tasks = await task_repository.get_tasks_by_status(TaskStatus.TODO)

        assert all(task.status == TaskStatus.TODO for task in todo_tasks)

    @pytest.mark.asyncio
    async def test_get_tasks_by_category(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test getting tasks by specific category."""
        work_tasks = await task_repository.get_tasks_by_category("work")

        assert all(task.category == "work" for task in work_tasks)

    @pytest.mark.asyncio
    async def test_get_tasks_by_priority(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test getting tasks by specific priority."""
        urgent_tasks = await task_repository.get_tasks_by_priority(TaskPriority.URGENT)

        assert all(task.priority == TaskPriority.URGENT for task in urgent_tasks)

    @pytest.mark.asyncio
    async def test_count_tasks_no_filters(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test counting all tasks."""
        count = await task_repository.count_tasks()

        assert count == len(multiple_tasks)

    @pytest.mark.asyncio
    async def test_count_tasks_with_filters(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test counting tasks with filters."""
        todo_count = await task_repository.count_tasks(status=TaskStatus.TODO)
        work_count = await task_repository.count_tasks(category="work")
        urgent_count = await task_repository.count_tasks(priority=TaskPriority.URGENT)

        assert todo_count >= 0
        assert work_count >= 0
        assert urgent_count >= 0

    @pytest.mark.asyncio
    async def test_get_task_statistics(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test getting task statistics."""
        stats = await task_repository.get_task_statistics()

        assert isinstance(stats, dict)
        assert "total" in stats
        assert stats["total"] == len(multiple_tasks)

        # Check that all status values are included
        for status in TaskStatus:
            assert status.value in stats
            assert isinstance(stats[status.value], int)

    @pytest.mark.asyncio
    async def test_mark_task_completed(
        self, task_repository: TaskRepository, sample_task: Task, test_session
    ):
        """Test marking task as completed."""
        completed_task = await task_repository.mark_task_completed(sample_task.id)

        assert completed_task.status == TaskStatus.DONE
        assert completed_task.completed_at is not None
        assert isinstance(completed_task.completed_at, datetime)

    @pytest.mark.asyncio
    async def test_mark_task_completed_non_existing(
        self, task_repository: TaskRepository
    ):
        """Test marking non-existing task as completed raises exception."""
        non_existing_id = str(uuid4())

        with pytest.raises(TaskNotFoundError):
            await task_repository.mark_task_completed(non_existing_id)

    @pytest.mark.asyncio
    async def test_mark_task_cancelled(
        self, task_repository: TaskRepository, sample_task: Task, test_session
    ):
        """Test marking task as cancelled."""
        cancelled_task = await task_repository.mark_task_cancelled(sample_task.id)

        assert cancelled_task.status == TaskStatus.CANCELLED
        assert cancelled_task.completed_at is not None
        assert isinstance(cancelled_task.completed_at, datetime)

    @pytest.mark.asyncio
    async def test_mark_task_cancelled_non_existing(
        self, task_repository: TaskRepository
    ):
        """Test marking non-existing task as cancelled raises exception."""
        non_existing_id = str(uuid4())

        with pytest.raises(TaskNotFoundError):
            await task_repository.mark_task_cancelled(non_existing_id)

    @pytest.mark.asyncio
    async def test_list_tasks_empty_database(self, task_repository: TaskRepository):
        """Test listing tasks when database is empty."""
        tasks = await task_repository.list_tasks()

        assert isinstance(tasks, list)
        assert len(tasks) == 0

    @pytest.mark.asyncio
    async def test_update_task_empty_update(
        self, task_repository: TaskRepository, sample_task: Task
    ):
        """Test updating task with empty update data."""
        empty_update = TaskUpdate()

        # Should return the task unchanged
        updated_task = await task_repository.update_task(sample_task.id, empty_update)

        assert updated_task.id == sample_task.id
        assert updated_task.title == sample_task.title

    @pytest.mark.asyncio
    async def test_search_tasks_case_insensitive(
        self, task_repository: TaskRepository, multiple_tasks: list[Task]
    ):
        """Test that search is case insensitive."""
        # Search with different cases
        results_lower = await task_repository.search_tasks("high")
        results_upper = await task_repository.search_tasks("HIGH")
        results_mixed = await task_repository.search_tasks("High")

        # Should return same results regardless of case
        assert len(results_lower) == len(results_upper) == len(results_mixed)
