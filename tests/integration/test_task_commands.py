"""Integration tests for the CLI task commands."""

import pytest
from datetime import datetime, timedelta, UTC
from unittest.mock import patch, AsyncMock
from typer.testing import CliRunner

from src.Python02.commands.tasks import app
from src.Python02.database.models.task import Task, TaskPriority, TaskStatus
from src.Python02.models.schemas.task import TaskCreate


class TestTaskCommandsIntegration:
    """Integration tests for task CLI commands."""

    @pytest.fixture
    def cli_runner(self):
        """Create a CLI runner for testing."""
        return CliRunner()

    @pytest.fixture
    def mock_get_task_service(self, task_service):
        """Mock the get_task_service function to return our test service."""

        async def mock_service():
            yield task_service

        return mock_service

    def test_add_task_interactive(self, cli_runner, mock_get_task_service):
        """Test adding a task interactively."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Prompt.ask") as mock_prompt:
                # Mock user inputs
                mock_prompt.side_effect = [
                    "Test Task",  # title
                    "Test description",  # description
                    "work",  # category
                    "2",  # priority (medium)
                    "test,cli",  # tags
                    "",  # due_date (empty)
                ]

                result = cli_runner.invoke(app, ["add"])

                assert result.exit_code == 0
                assert "Task created successfully" in result.stdout

    def test_add_task_validation_error(self, cli_runner, mock_get_task_service):
        """Test adding a task with validation error."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Prompt.ask") as mock_prompt:
                # Mock user inputs with empty title
                mock_prompt.side_effect = [
                    "",  # empty title
                    "Test description",
                    "work",
                    "2",
                    "",
                    "",
                ]

                result = cli_runner.invoke(app, ["add"])

                assert result.exit_code == 1
                assert "Error creating task" in result.stdout

    def test_list_tasks_no_filters(
        self, cli_runner, mock_get_task_service, multiple_tasks
    ):
        """Test listing all tasks without filters."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["list"])

            assert result.exit_code == 0
            assert "Tasks (" in result.stdout
            assert "found)" in result.stdout

    def test_list_tasks_with_status_filter(
        self, cli_runner, mock_get_task_service, multiple_tasks
    ):
        """Test listing tasks with status filter."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["list", "--status", "todo"])

            assert result.exit_code == 0

    def test_list_tasks_with_category_filter(
        self, cli_runner, mock_get_task_service, multiple_tasks
    ):
        """Test listing tasks with category filter."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["list", "--category", "work"])

            assert result.exit_code == 0

    def test_list_tasks_with_priority_filter(
        self, cli_runner, mock_get_task_service, multiple_tasks
    ):
        """Test listing tasks with priority filter."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["list", "--priority", "high"])

            assert result.exit_code == 0

    def test_list_tasks_overdue(
        self, cli_runner, mock_get_task_service, multiple_tasks
    ):
        """Test listing overdue tasks."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["list", "--overdue"])

            assert result.exit_code == 0

    def test_list_tasks_with_limit(
        self, cli_runner, mock_get_task_service, multiple_tasks
    ):
        """Test listing tasks with limit."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["list", "--limit", "2"])

            assert result.exit_code == 0

    def test_list_tasks_invalid_status(self, cli_runner, mock_get_task_service):
        """Test listing tasks with invalid status."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["list", "--status", "invalid"])

            assert result.exit_code == 0
            assert "Invalid status" in result.stdout

    def test_list_tasks_invalid_priority(self, cli_runner, mock_get_task_service):
        """Test listing tasks with invalid priority."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["list", "--priority", "invalid"])

            assert result.exit_code == 0
            assert "Invalid priority" in result.stdout

    def test_list_tasks_no_results(self, cli_runner, mock_get_task_service):
        """Test listing tasks when no tasks match criteria."""
        # Mock empty task service
        empty_service = AsyncMock()
        empty_service.get_overdue_tasks.return_value = []
        empty_service.repository.list_tasks.return_value = []

        async def mock_empty_service():
            yield empty_service

        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_empty_service(),
        ):
            result = cli_runner.invoke(app, ["list"])

            assert result.exit_code == 0
            assert "No tasks found" in result.stdout

    def test_show_task_existing(self, cli_runner, mock_get_task_service, sample_task):
        """Test showing an existing task."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["show", sample_task.id])

            assert result.exit_code == 0
            assert "Task Details" in result.stdout
            assert sample_task.title in result.stdout

    def test_show_task_non_existing(self, cli_runner, mock_get_task_service):
        """Test showing a non-existing task."""
        # Mock service to return None for non-existing task
        service = AsyncMock()
        service.get_task.return_value = None

        async def mock_service():
            yield service

        with patch(
            "src.Python02.commands.tasks.get_task_service", return_value=mock_service()
        ):
            result = cli_runner.invoke(app, ["show", "non-existing-id"])

            assert result.exit_code == 1
            assert "not found" in result.stdout

    def test_update_task_interactive(
        self, cli_runner, mock_get_task_service, sample_task
    ):
        """Test updating a task interactively."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Prompt.ask") as mock_prompt:
                # Mock user inputs
                mock_prompt.side_effect = [
                    "Updated Title",  # title
                    "Updated description",  # description
                    "updated-work",  # category
                    "3",  # status (in_progress)
                    "3",  # priority (high)
                    "updated,tags",  # tags
                    "",  # due_date (empty)
                ]

                result = cli_runner.invoke(app, ["update", sample_task.id])

                assert result.exit_code == 0
                assert "Task updated successfully" in result.stdout

    def test_update_task_no_changes(
        self, cli_runner, mock_get_task_service, sample_task
    ):
        """Test updating a task with no changes."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Prompt.ask") as mock_prompt:
                # Mock user inputs - all empty (no changes)
                mock_prompt.side_effect = ["", "", "", "", "", "", ""]

                result = cli_runner.invoke(app, ["update", sample_task.id])

                assert result.exit_code == 0

    def test_update_task_non_existing(self, cli_runner, mock_get_task_service):
        """Test updating a non-existing task."""
        # Mock service to return None for non-existing task
        service = AsyncMock()
        service.get_task.return_value = None

        async def mock_service():
            yield service

        with patch(
            "src.Python02.commands.tasks.get_task_service", return_value=mock_service()
        ):
            result = cli_runner.invoke(app, ["update", "non-existing-id"])

            assert result.exit_code == 1
            assert "not found" in result.stdout

    def test_update_task_validation_error(
        self, cli_runner, mock_get_task_service, sample_task
    ):
        """Test updating a task with validation error."""
        with patch(
            "src.Python.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Prompt.ask") as mock_prompt:
                # Mock invalid due date
                mock_prompt.side_effect = [
                    "",  # title
                    "",  # description
                    "",  # category
                    "",  # status
                    "",  # priority
                    "",  # tags
                    "invalid-date",  # invalid due_date
                ]

                result = cli_runner.invoke(app, ["update", sample_task.id])

                # Should show error message but not crash
                assert "Invalid date format" in result.stdout

    def test_delete_task_with_confirmation(
        self, cli_runner, mock_get_task_service, sample_task
    ):
        """Test deleting a task with confirmation."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Confirm.ask", return_value=True):
                result = cli_runner.invoke(app, ["delete", sample_task.id])

                assert result.exit_code == 0
                assert "Task deleted successfully" in result.stdout

    def test_delete_task_cancelled(
        self, cli_runner, mock_get_task_service, sample_task
    ):
        """Test deleting a task but cancelling."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Confirm.ask", return_value=False):
                result = cli_runner.invoke(app, ["delete", sample_task.id])

                assert result.exit_code == 0
                assert "Task deletion cancelled" in result.stdout

    def test_delete_task_force(self, cli_runner, mock_get_task_service, sample_task):
        """Test deleting a task with force flag."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["delete", sample_task.id, "--force"])

            assert result.exit_code == 0
            assert "Task deleted successfully" in result.stdout

    def test_delete_task_non_existing(self, cli_runner, mock_get_task_service):
        """Test deleting a non-existing task."""
        # Mock service to return None for non-existing task
        service = AsyncMock()
        service.get_task.return_value = None

        async def mock_service():
            yield service

        with patch(
            "src.Python02.commands.tasks.get_task_service", return_value=mock_service()
        ):
            result = cli_runner.invoke(app, ["delete", "non-existing-id"])

            assert result.exit_code == 1
            assert "not found" in result.stdout

    def test_delete_task_failure(self, cli_runner, mock_get_task_service, sample_task):
        """Test delete task failure."""
        # Mock service to return False for delete operation
        service = AsyncMock()
        service.get_task.return_value = sample_task
        service.delete_task.return_value = False

        async def mock_service():
            yield service

        with patch(
            "src.Python02.commands.tasks.get_task_service", return_value=mock_service()
        ):
            with patch("src.Python02.commands.tasks.Confirm.ask", return_value=True):
                result = cli_runner.invoke(app, ["delete", sample_task.id])

                assert result.exit_code == 1
                assert "Failed to delete task" in result.stdout

    def test_export_tasks_json(self, cli_runner, mock_get_task_service, multiple_tasks):
        """Test exporting tasks to JSON."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(
                app, ["export", "--format", "json", "--output", "test_tasks"]
            )

            assert result.exit_code == 0
            assert "Tasks exported successfully" in result.stdout

    def test_export_tasks_csv(self, cli_runner, mock_get_task_service, multiple_tasks):
        """Test exporting tasks to CSV."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(
                app, ["export", "--format", "csv", "--output", "test_tasks"]
            )

            assert result.exit_code == 0
            assert "Tasks exported successfully" in result.stdout

    def test_export_tasks_invalid_format(self, cli_runner, mock_get_task_service):
        """Test exporting tasks with invalid format."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["export", "--format", "invalid"])

            assert result.exit_code == 1
            assert "Invalid format" in result.stdout

    def test_export_tasks_with_filters(
        self, cli_runner, mock_get_task_service, multiple_tasks
    ):
        """Test exporting tasks with filters."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(
                app,
                [
                    "export",
                    "--format",
                    "json",
                    "--status",
                    "todo",
                    "--include-completed",
                    "false",
                ],
            )

            assert result.exit_code == 0

    def test_export_tasks_failure(self, cli_runner, mock_get_task_service):
        """Test export failure."""
        # Mock service to return False for export operation
        service = AsyncMock()
        service.export_tasks_to_json.return_value = False

        async def mock_service():
            yield service

        with patch(
            "src.Python02.commands.tasks.get_task_service", return_value=mock_service()
        ):
            result = cli_runner.invoke(app, ["export"])

            assert result.exit_code == 1
            assert "Failed to export tasks" in result.stdout

    def test_show_stats(self, cli_runner, mock_get_task_service, multiple_tasks):
        """Test showing task statistics."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["stats"])

            assert result.exit_code == 0
            assert "Task Overview" in result.stdout
            assert "By Status" in result.stdout
            assert "By Priority" in result.stdout

    def test_search_tasks(self, cli_runner, mock_get_task_service, multiple_tasks):
        """Test searching tasks."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["search", "Task"])

            assert result.exit_code == 0

    def test_search_tasks_with_limit(
        self, cli_runner, mock_get_task_service, multiple_tasks
    ):
        """Test searching tasks with limit."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            result = cli_runner.invoke(app, ["search", "Task", "--limit", "5"])

            assert result.exit_code == 0

    def test_search_tasks_no_results(self, cli_runner, mock_get_task_service):
        """Test searching tasks with no results."""
        # Mock service to return empty list
        service = AsyncMock()
        service.search_tasks.return_value = []

        async def mock_service():
            yield service

        with patch(
            "src.Python02.commands.tasks.get_task_service", return_value=mock_service()
        ):
            result = cli_runner.invoke(app, ["search", "nonexistent"])

            assert result.exit_code == 0
            assert "No tasks found matching" in result.stdout

    def test_add_task_with_due_date(self, cli_runner, mock_get_task_service):
        """Test adding a task with due date."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Prompt.ask") as mock_prompt:
                future_date = (datetime.now(UTC) + timedelta(days=7)).strftime(
                    "%Y-%m-%d"
                )
                mock_prompt.side_effect = [
                    "Task with due date",
                    "Description",
                    "work",
                    "3",  # high priority
                    "urgent,deadline",
                    future_date,
                ]

                result = cli_runner.invoke(app, ["add"])

                assert result.exit_code == 0
                assert "Task created successfully" in result.stdout

    def test_add_task_invalid_due_date_format(self, cli_runner, mock_get_task_service):
        """Test adding a task with invalid due date format."""
        with patch(
            "src.Python02.commands.tasks.get_task_service",
            return_value=mock_get_task_service(),
        ):
            with patch("src.Python02.commands.tasks.Prompt.ask") as mock_prompt:
                mock_prompt.side_effect = [
                    "Task with invalid due date",
                    "Description",
                    "work",
                    "2",
                    "",
                    "invalid-date-format",
                ]

                result = cli_runner.invoke(app, ["add"])

                assert result.exit_code == 0  # Should still create task
                assert "Invalid date format" in result.stdout
                assert "Task created successfully" in result.stdout

    def test_show_task_with_overdue_warning(self, cli_runner, mock_get_task_service):
        """Test showing an overdue task displays warning."""
        # Create an overdue task
        overdue_task = Task(
            id="overdue-task-id",
            title="Overdue Task",
            category="urgent",
            priority=TaskPriority.HIGH,
            status=TaskStatus.TODO,
            due_date=datetime.now(UTC) - timedelta(days=2),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )

        # Mock service to return the overdue task
        service = AsyncMock()
        from src.Python02.models.schemas.task import TaskResponse

        service.get_task.return_value = TaskResponse.model_validate(overdue_task)

        async def mock_service():
            yield service

        with patch(
            "src.Python02.commands.tasks.get_task_service", return_value=mock_service()
        ):
            result = cli_runner.invoke(app, ["show", "overdue-task-id"])

            assert result.exit_code == 0
            assert "OVERDUE" in result.stdout

    def test_cli_command_error_handling(self, cli_runner):
        """Test CLI command error handling."""
        # Test with invalid command
        result = cli_runner.invoke(app, ["invalid-command"])
        assert result.exit_code != 0

    def test_format_datetime_functions(self):
        """Test utility functions for date formatting."""
        from src.Python02.commands.tasks import (
            format_datetime,
            format_date,
            get_overdue_style,
        )

        now = datetime.now(UTC)

        # Test format_datetime
        assert format_datetime(now) == now.strftime("%Y-%m-%d %H:%M")
        assert format_datetime(None) == "-"

        # Test format_date
        assert format_date(now) == now.strftime("%Y-%m-%d")
        assert format_date(None) == "-"

        # Test get_overdue_style
        past_date = now - timedelta(days=1)
        near_future = now + timedelta(hours=12)
        far_future = now + timedelta(days=7)

        assert get_overdue_style(past_date, TaskStatus.TODO) == "bold red"
        assert get_overdue_style(near_future, TaskStatus.TODO) == "bold yellow"
        assert get_overdue_style(far_future, TaskStatus.TODO) == ""
        assert (
            get_overdue_style(past_date, TaskStatus.DONE) == ""
        )  # Completed tasks not styled

    def test_priority_and_status_mappings(self):
        """Test that color and icon mappings are defined correctly."""
        from src.Python02.commands.tasks import (
            PRIORITY_COLORS,
            STATUS_COLORS,
            STATUS_ICONS,
            PRIORITY_ICONS,
        )

        # Test all priorities have colors and icons
        for priority in TaskPriority:
            assert priority in PRIORITY_COLORS
            assert priority in PRIORITY_ICONS

        # Test all statuses have colors and icons
        for status in TaskStatus:
            assert status in STATUS_COLORS
            assert status in STATUS_ICONS

    @pytest.mark.asyncio
    async def test_integration_with_real_database(self, test_session, task_repository):
        """Test CLI integration with real database operations."""
        # Create a real task in the test database
        task_data = TaskCreate(
            title="Integration Test Task",
            category="integration",
            priority=TaskPriority.HIGH,
            tags=["integration", "test"],
        )

        task = await task_repository.create_task(task_data)
        await test_session.commit()

        # Verify task was created
        retrieved_task = await task_repository.get_task(task.id)
        assert retrieved_task is not None
        assert retrieved_task.title == "Integration Test Task"

        # Test update
        from src.Python02.models.schemas.task import TaskUpdate

        update_data = TaskUpdate(status=TaskStatus.DONE)
        updated_task = await task_repository.update_task(task.id, update_data)
        await test_session.commit()

        assert updated_task.status == TaskStatus.DONE
        assert updated_task.completed_at is not None

        # Test delete
        result = await task_repository.delete_task(task.id)
        await test_session.commit()
        assert result is True

        # Verify deletion
        deleted_task = await task_repository.get_task(task.id)
        assert deleted_task is None
