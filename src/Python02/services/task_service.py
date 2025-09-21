"""Task service layer for business logic and complex operations."""

import csv
import json
from datetime import datetime, timedelta, UTC
from pathlib import Path
from typing import Any, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from ..database.models.task import Task, TaskPriority, TaskStatus
from ..models.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from ..repositories.task_repository import TaskRepository


class TaskValidationError(Exception):
    """Raised when task validation fails."""

    pass


class TaskStatistics:
    """Task statistics data model."""

    def __init__(
        self,
        total_tasks: int = 0,
        completed_tasks: int = 0,
        overdue_tasks: int = 0,
        by_status: dict[TaskStatus, int] | None = None,
        by_priority: dict[TaskPriority, int] | None = None,
        by_category: dict[str, int] | None = None,
        completion_rate: float = 0.0,
        avg_completion_time_days: float = 0.0,
    ):
        self.total_tasks = total_tasks
        self.completed_tasks = completed_tasks
        self.overdue_tasks = overdue_tasks
        self.by_status = by_status or {}
        self.by_priority = by_priority or {}
        self.by_category = by_category or {}
        self.completion_rate = completion_rate
        self.avg_completion_time_days = avg_completion_time_days

    def to_dict(self) -> dict[str, Any]:
        """Convert statistics to dictionary."""
        return {
            "total_tasks": self.total_tasks,
            "completed_tasks": self.completed_tasks,
            "overdue_tasks": self.overdue_tasks,
            "completion_rate": self.completion_rate,
            "avg_completion_time_days": self.avg_completion_time_days,
            "by_status": {
                (status if isinstance(status, str) else status.value): count
                for status, count in self.by_status.items()
            },
            "by_priority": {
                (priority if isinstance(priority, str) else priority.value): count
                for priority, count in self.by_priority.items()
            },
            "by_category": self.by_category,
        }


class TaskService:
    """Service layer for task business logic and complex operations."""

    def __init__(self, session: AsyncSession):
        """Initialize task service with database session."""
        self.session = session
        self.repository = TaskRepository(session)

    def validate_task_data(self, task_data: TaskCreate | TaskUpdate) -> None:
        """Validate task data before creation or update."""
        if isinstance(task_data, TaskCreate):
            # Required field validations for creation
            if not task_data.title or not task_data.title.strip():
                raise TaskValidationError("Task title is required and cannot be empty")

            if not task_data.werkgroep_id:
                raise TaskValidationError("Werkgroep is required")

            if not task_data.category_id:
                raise TaskValidationError("Category is required")

        # Due date validation - handle both naive and aware datetimes
        if task_data.due_date:
            # If due_date is naive, make it aware (assume UTC)
            if task_data.due_date.tzinfo is None:
                due_date_aware = task_data.due_date.replace(tzinfo=UTC)
            else:
                due_date_aware = task_data.due_date

            if due_date_aware < datetime.now(UTC):
                raise TaskValidationError("Due date cannot be in the past")

        # Tags validation
        if task_data.tags and len(task_data.tags) > 10:
            raise TaskValidationError("Maximum 10 tags allowed per task")

        # Title length validation
        if (
            hasattr(task_data, "title")
            and task_data.title
            and len(task_data.title) > 255
        ):
            raise TaskValidationError("Task title cannot exceed 255 characters")

    def calculate_priority_score(
        self, priority: TaskPriority, due_date: Optional[datetime] = None
    ) -> int:
        """Calculate numeric priority score for sorting and analysis."""
        base_scores = {
            TaskPriority.LOW: 1,
            TaskPriority.MEDIUM: 2,
            TaskPriority.HIGH: 3,
            TaskPriority.URGENT: 4,
        }

        score = base_scores[priority]

        # Boost score if due soon
        if due_date:
            days_until_due = (due_date - datetime.now(UTC)).days
            if days_until_due <= 1:
                score += 2  # Due today or overdue
            elif days_until_due <= 3:
                score += 1  # Due within 3 days

        return score

    async def create_task(self, task_data: TaskCreate) -> TaskResponse:
        """Create a new task with validation."""
        self.validate_task_data(task_data)

        task = await self.repository.create_task(task_data)
        await self.session.commit()

        return TaskResponse.model_validate(task)

    async def get_task(self, task_id: str | UUID) -> Optional[TaskResponse]:
        """Get a task by ID."""
        task = await self.repository.get_task(str(task_id))
        return TaskResponse.model_validate(task) if task else None

    async def update_task(
        self, task_id: str | UUID, task_data: TaskUpdate
    ) -> Optional[TaskResponse]:
        """Update a task with validation."""
        self.validate_task_data(task_data)

        try:
            task = await self.repository.update_task(str(task_id), task_data)
            await self.session.commit()
            return TaskResponse.model_validate(task)
        except Exception:
            return None

    async def delete_task(self, task_id: str | UUID) -> bool:
        """Delete a task."""
        result = await self.repository.delete_task(str(task_id))
        if result:
            await self.session.commit()
        return result

    async def get_overdue_tasks(self) -> list[TaskResponse]:
        """Get all overdue tasks."""
        tasks = await self.repository.get_overdue_tasks()
        return [TaskResponse.model_validate(task) for task in tasks]

    async def get_due_soon_tasks(self, days: int = 3) -> list[TaskResponse]:
        """Get tasks due within specified days."""
        now = datetime.now(UTC)
        future_date = now + timedelta(days=days)

        tasks = await self.repository.get_tasks_by_due_date(
            start_date=now, end_date=future_date, include_completed=False
        )
        return [TaskResponse.model_validate(task) for task in tasks]

    async def get_tasks_by_category(self, category: str) -> list[TaskResponse]:
        """Get all tasks in a specific category."""
        tasks = await self.repository.get_tasks_by_category(category)
        return [TaskResponse.model_validate(task) for task in tasks]

    async def get_tasks_by_priority(self, priority: TaskPriority) -> list[TaskResponse]:
        """Get all tasks with specific priority."""
        tasks = await self.repository.get_tasks_by_priority(priority)
        return [TaskResponse.model_validate(task) for task in tasks]

    async def get_tasks_by_status(self, status: TaskStatus) -> list[TaskResponse]:
        """Get all tasks with specific status."""
        tasks = await self.repository.get_tasks_by_status(status)
        return [TaskResponse.model_validate(task) for task in tasks]

    async def search_tasks(self, query: str) -> list[TaskResponse]:
        """Search tasks by title, description, or tags."""
        tasks = await self.repository.search_tasks(query)
        return [TaskResponse.model_validate(task) for task in tasks]

    async def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        werkgroep_id: Optional[str] = None,
        category_id: Optional[str] = None,
        owner_id: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Task]:
        """List tasks with optional filters."""
        # Build dynamic query based on filters
        query = select(Task)

        # Apply filters
        if status:
            query = query.where(Task.status == status)
        if priority:
            query = query.where(Task.priority == priority)
        if werkgroep_id:
            query = query.where(Task.werkgroep_id == werkgroep_id)
        if category_id:
            query = query.where(Task.category_id == category_id)
        if owner_id:
            query = query.where(Task.owner_id == owner_id)
        if search:
            query = query.where(
                Task.title.ilike(f"%{search}%") | Task.description.ilike(f"%{search}%")
            )

        # Apply pagination
        query = query.offset(offset).limit(limit)

        # Execute query
        result = await self.session.execute(query)
        tasks = result.scalars().all()

        return list(tasks)

    async def mark_task_completed(self, task_id: str | UUID) -> Optional[TaskResponse]:
        """Mark a task as completed."""
        try:
            task = await self.repository.mark_task_completed(str(task_id))
            await self.session.commit()
            return TaskResponse.model_validate(task)
        except Exception:
            return None

    async def bulk_update_status(self, task_ids: list[str], status: TaskStatus) -> int:
        """Update status for multiple tasks."""
        updated_count = 0
        for task_id in task_ids:
            try:
                update_data = TaskUpdate(status=status)  # type: ignore[call-arg]
                result = await self.repository.update_task(task_id, update_data)
                if result:
                    updated_count += 1
            except Exception:
                continue

        await self.session.commit()
        return updated_count

    async def bulk_update_priority(
        self, task_ids: list[str], priority: TaskPriority
    ) -> int:
        """Update priority for multiple tasks."""
        updated_count = 0
        for task_id in task_ids:
            try:
                update_data = TaskUpdate(priority=priority)  # type: ignore[call-arg]
                result = await self.repository.update_task(task_id, update_data)
                if result:
                    updated_count += 1
            except Exception:
                continue

        await self.session.commit()
        return updated_count

    async def bulk_delete_tasks(self, task_ids: list[str]) -> int:
        """Delete multiple tasks."""
        deleted_count = 0
        for task_id in task_ids:
            result = await self.repository.delete_task(task_id)
            if result:
                deleted_count += 1

        await self.session.commit()
        return deleted_count

    async def get_task_statistics(self) -> TaskStatistics:
        """Calculate comprehensive task statistics."""
        # Total tasks
        total_result = await self.session.execute(select(func.count(Task.id)))
        total_tasks = total_result.scalar() or 0

        # Completed tasks
        completed_result = await self.session.execute(
            select(func.count(Task.id)).where(Task.status == TaskStatus.DONE)
        )
        completed_tasks = completed_result.scalar() or 0

        # Overdue tasks
        now = datetime.now(UTC)
        overdue_result = await self.session.execute(
            select(func.count(Task.id)).where(
                and_(
                    Task.due_date < now,
                    Task.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS]),
                )
            )
        )
        overdue_tasks = overdue_result.scalar() or 0

        # Statistics by status
        status_result = await self.session.execute(
            select(Task.status, func.count(Task.id)).group_by(Task.status)
        )
        by_status = {row[0]: row[1] for row in status_result.fetchall()}

        # Statistics by priority
        priority_result = await self.session.execute(
            select(Task.priority, func.count(Task.id)).group_by(Task.priority)
        )
        by_priority = {row[0]: row[1] for row in priority_result.fetchall()}

        # Statistics by category (using relationship)
        from ..database.models.category import Category

        category_result = await self.session.execute(
            select(Category.name, func.count(Task.id))
            .join(Task, Task.category_id == Category.id)
            .group_by(Category.name)
        )
        by_category = {row[0]: row[1] for row in category_result.fetchall()}

        # Completion rate
        completion_rate = (
            (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0.0
        )

        # Average completion time
        avg_completion_result = await self.session.execute(
            select(
                func.avg(
                    func.julianday(Task.completed_at) - func.julianday(Task.created_at)
                )
            ).where(Task.completed_at.is_not(None))
        )
        avg_completion_time_days = avg_completion_result.scalar() or 0.0

        return TaskStatistics(
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            overdue_tasks=overdue_tasks,
            by_status=by_status,
            by_priority=by_priority,
            by_category=by_category,
            completion_rate=completion_rate,
            avg_completion_time_days=avg_completion_time_days,
        )

    async def export_tasks_to_json(
        self, file_path: str | Path, include_completed: bool = True
    ) -> bool:
        """Export tasks to JSON file."""
        try:
            query = select(Task)
            if not include_completed:
                query = query.where(Task.status != TaskStatus.DONE)

            result = await self.session.execute(query.order_by(Task.created_at))
            tasks = result.scalars().all()

            tasks_data = []
            for task in tasks:
                task_dict = {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "category_id": task.category_id,
                    "tags": task.tags,
                    "priority": task.priority
                    if isinstance(task.priority, str)
                    else task.priority.value,
                    "status": task.status
                    if isinstance(task.status, str)
                    else task.status.value,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "completed_at": task.completed_at.isoformat()
                    if task.completed_at
                    else None,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat(),
                }
                tasks_data.append(task_dict)

            export_data = {
                "export_timestamp": datetime.now(UTC).isoformat(),
                "total_tasks": len(tasks_data),
                "tasks": tasks_data,
            }

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"JSON Export error: {e}")
            import traceback

            traceback.print_exc()
            return False

    async def export_tasks_to_csv(
        self, file_path: str | Path, include_completed: bool = True
    ) -> bool:
        """Export tasks to CSV file."""
        try:
            query = select(Task)
            if not include_completed:
                query = query.where(Task.status != TaskStatus.DONE)

            result = await self.session.execute(query.order_by(Task.created_at))
            tasks = result.scalars().all()

            fieldnames = [
                "id",
                "title",
                "description",
                "category_id",
                "tags",
                "priority",
                "status",
                "due_date",
                "completed_at",
                "created_at",
                "updated_at",
            ]

            with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for task in tasks:
                    row = {
                        "id": task.id,
                        "title": task.title,
                        "description": task.description or "",
                        "category_id": task.category_id,
                        "tags": ",".join(task.tags) if task.tags else "",
                        "priority": task.priority
                        if isinstance(task.priority, str)
                        else task.priority.value,
                        "status": task.status
                        if isinstance(task.status, str)
                        else task.status.value,
                        "due_date": task.due_date.isoformat() if task.due_date else "",
                        "completed_at": task.completed_at.isoformat()
                        if task.completed_at
                        else "",
                        "created_at": task.created_at.isoformat(),
                        "updated_at": task.updated_at.isoformat(),
                    }
                    writer.writerow(row)

            return True

        except Exception as e:
            print(f"CSV Export error: {e}")
            import traceback

            traceback.print_exc()
            return False

    async def get_upcoming_reminders(self, days_ahead: int = 7) -> list[dict[str, Any]]:
        """Get tasks with due dates in the next N days for reminders."""
        now = datetime.now(UTC)
        future_date = now + timedelta(days=days_ahead)

        query = (
            select(Task)
            .where(
                and_(
                    Task.due_date.between(now, future_date),
                    Task.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS]),
                )
            )
            .order_by(Task.due_date)
        )

        result = await self.session.execute(query)
        tasks = result.scalars().all()

        reminders = []
        for task in tasks:
            if task.due_date:
                # Handle timezone-aware comparison
                due_date = task.due_date
                if due_date.tzinfo is None:
                    due_date = due_date.replace(tzinfo=UTC)
                days_until_due = (due_date - now).days
                hours_until_due = (due_date - now).total_seconds() / 3600

                reminder = {
                    "task_id": task.id,
                    "title": task.title,
                    "category_id": task.category_id,
                    "priority": task.priority
                    if isinstance(task.priority, str)
                    else task.priority.value,
                    "due_date": task.due_date,
                    "days_until_due": days_until_due,
                    "hours_until_due": round(hours_until_due, 1),
                    "is_overdue": due_date < now,
                    "urgency_level": self._calculate_urgency_level(
                        days_until_due, task.priority
                    ),
                }
                reminders.append(reminder)

        return reminders

    def _calculate_urgency_level(
        self, days_until_due: int, priority: TaskPriority
    ) -> str:
        """Calculate urgency level based on due date and priority."""
        if days_until_due < 0:
            return "OVERDUE"
        elif days_until_due == 0:
            return "DUE_TODAY"
        elif days_until_due <= 1:
            return (
                "URGENT"
                if priority in [TaskPriority.HIGH, TaskPriority.URGENT]
                else "HIGH"
            )
        elif days_until_due <= 3:
            return (
                "HIGH"
                if priority in [TaskPriority.HIGH, TaskPriority.URGENT]
                else "MEDIUM"
            )
        else:
            return "MEDIUM" if priority == TaskPriority.URGENT else "LOW"
