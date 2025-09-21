"""Task repository for database operations."""

from datetime import datetime, UTC
from typing import Optional, Sequence
from uuid import uuid4

from sqlalchemy import and_, or_, func, select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from ..database.models.task import Task, TaskPriority, TaskStatus
from ..models.schemas.task import TaskCreate, TaskUpdate
from .base import BaseRepository


class TaskNotFoundError(Exception):
    """Raised when a task is not found."""

    pass


class TaskRepository(BaseRepository[Task]):
    """Repository for task database operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, Task)

    async def create_task(self, task_data: TaskCreate) -> Task:
        """Create a new task."""
        try:
            task_dict = task_data.model_dump(exclude_defaults=False, exclude_unset=False)
            # Generate UUID for the task ID
            task_dict["id"] = str(uuid4())

            task = Task(**task_dict)
            self.session.add(task)
            await self.session.flush()
            await self.session.refresh(task)
            return task
        except IntegrityError as e:
            await self.session.rollback()
            raise ValueError(f"Failed to create task: {str(e)}")

    async def get_task(self, task_id: str) -> Optional[Task]:
        """Get task by ID."""
        result = await self.session.execute(select(Task).where(Task.id == task_id))
        return result.scalar_one_or_none()

    async def get_task_or_raise(self, task_id: str) -> Task:
        """Get task by ID or raise TaskNotFoundError."""
        task = await self.get_task(task_id)
        if not task:
            raise TaskNotFoundError(f"Task with ID {task_id} not found")
        return task

    async def update_task(self, task_id: str, update_data: TaskUpdate) -> Task:
        """Update an existing task."""
        try:
            # Get the existing task first
            task = await self.get_task_or_raise(task_id)

            # Filter out None values from update data
            update_dict = {
                k: v
                for k, v in update_data.model_dump(exclude_unset=True).items()
                if v is not None
            }

            if not update_dict:
                return task  # No changes to apply

            # Special handling for status changes
            if "status" in update_dict:
                if update_dict["status"] in (TaskStatus.DONE, TaskStatus.CANCELLED):
                    update_dict["completed_at"] = datetime.now(UTC)
                elif task.completed_at and update_dict["status"] in (
                    TaskStatus.TODO,
                    TaskStatus.IN_PROGRESS,
                ):
                    # Reset completed_at if changing from completed status
                    update_dict["completed_at"] = None

            # Update the task
            for key, value in update_dict.items():
                setattr(task, key, value)

            await self.session.flush()
            await self.session.refresh(task)
            return task
        except IntegrityError as e:
            await self.session.rollback()
            raise ValueError(f"Failed to update task: {str(e)}")

    async def delete_task(self, task_id: str) -> bool:
        """Delete a task by ID."""
        result = await self.session.execute(delete(Task).where(Task.id == task_id))
        return result.rowcount > 0

    async def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        category: Optional[str] = None,
        priority: Optional[TaskPriority] = None,
        tags: Optional[list[str]] = None,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "created_at",
        order_desc: bool = False,
    ) -> Sequence[Task]:
        """List tasks with optional filtering."""
        query = select(Task)

        # Apply filters
        filters = []

        if status:
            filters.append(Task.status == status)

        if category:
            filters.append(Task.category == category)

        if priority:
            filters.append(Task.priority == priority)

        if tags:
            # Match any of the provided tags (OR operation)
            tag_conditions = []
            for tag in tags:
                # Using JSON contains for SQLite compatibility
                tag_conditions.append(
                    func.json_extract(Task.tags, "$").like(f'%"{tag}"%')
                )
            if tag_conditions:
                filters.append(or_(*tag_conditions))

        if filters:
            query = query.where(and_(*filters))

        # Add ordering
        if hasattr(Task, order_by):
            order_column = getattr(Task, order_by)
            if order_desc:
                order_column = order_column.desc()
            query = query.order_by(order_column)

        # Add pagination
        query = query.offset(offset).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def search_tasks(
        self,
        search_term: str,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Task]:
        """Full-text search for tasks."""
        search_pattern = f"%{search_term.lower()}%"

        query = (
            select(Task)
            .where(
                or_(
                    func.lower(Task.title).like(search_pattern),
                    func.lower(Task.description).like(search_pattern),
                    func.lower(Task.category).like(search_pattern),
                    # Search in tags JSON array
                    func.lower(func.json_extract(Task.tags, "$")).like(search_pattern),
                )
            )
            .order_by(Task.updated_at.desc())
        )

        query = query.offset(offset).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_tasks_by_due_date(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        include_completed: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Task]:
        """Get tasks by due date range."""
        query = select(Task)

        filters = []

        # Filter by due date range
        if start_date:
            filters.append(Task.due_date >= start_date)

        if end_date:
            filters.append(Task.due_date <= end_date)

        # Only include tasks with due dates
        filters.append(Task.due_date.is_not(None))

        # Exclude completed tasks unless requested
        if not include_completed:
            filters.append(Task.status.not_in([TaskStatus.DONE, TaskStatus.CANCELLED]))

        if filters:
            query = query.where(and_(*filters))

        query = query.order_by(Task.due_date.asc()).offset(offset).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_overdue_tasks(
        self,
        as_of_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Task]:
        """Get overdue tasks."""
        if as_of_date is None:
            as_of_date = datetime.now(UTC)

        query = (
            select(Task)
            .where(
                and_(
                    Task.due_date < as_of_date,
                    Task.due_date.is_not(None),
                    Task.status.not_in([TaskStatus.DONE, TaskStatus.CANCELLED]),
                )
            )
            .order_by(Task.due_date.asc())
        )

        query = query.offset(offset).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_tasks_by_status(
        self,
        status: TaskStatus,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Task]:
        """Get tasks by status."""
        query = select(Task).where(Task.status == status)
        query = query.order_by(Task.updated_at.desc()).offset(offset).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_tasks_by_category(
        self,
        category: str,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Task]:
        """Get tasks by category."""
        query = select(Task).where(Task.category == category)
        query = query.order_by(Task.updated_at.desc()).offset(offset).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_tasks_by_priority(
        self,
        priority: TaskPriority,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Task]:
        """Get tasks by priority."""
        query = select(Task).where(Task.priority == priority)
        query = query.order_by(Task.updated_at.desc()).offset(offset).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def count_tasks(
        self,
        status: Optional[TaskStatus] = None,
        category: Optional[str] = None,
        priority: Optional[TaskPriority] = None,
    ) -> int:
        """Count tasks with optional filtering."""
        query = select(func.count(Task.id))

        filters = []
        if status:
            filters.append(Task.status == status)
        if category:
            filters.append(Task.category == category)
        if priority:
            filters.append(Task.priority == priority)

        if filters:
            query = query.where(and_(*filters))

        result = await self.session.execute(query)
        return result.scalar() or 0

    async def get_task_statistics(self) -> dict[str, int]:
        """Get task statistics by status."""
        result = await self.session.execute(
            select(Task.status, func.count(Task.id)).group_by(Task.status)
        )

        stats = {status.value: 0 for status in TaskStatus}
        for status, count in result.all():
            stats[status] = count

        # Add total count
        stats["total"] = sum(stats.values())

        return stats

    async def mark_task_completed(self, task_id: str) -> Task:
        """Mark a task as completed."""
        # Get the existing task first
        task = await self.get_task_or_raise(task_id)

        # Update status and completion timestamp directly
        task.status = TaskStatus.DONE
        task.completed_at = datetime.now(UTC)

        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def mark_task_cancelled(self, task_id: str) -> Task:
        """Mark a task as cancelled."""
        # Get the existing task first
        task = await self.get_task_or_raise(task_id)

        # Update status and completion timestamp directly
        task.status = TaskStatus.CANCELLED
        task.completed_at = datetime.now(UTC)

        await self.session.flush()
        await self.session.refresh(task)
        return task
