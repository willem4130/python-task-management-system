"""Pydantic schemas for task management."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from ...database.models.task import TaskPriority, TaskStatus


class TaskBase(BaseModel):
    """Base task schema with common fields."""

    title: str = Field(..., min_length=1, max_length=255, description="Task title")
    description: Optional[str] = Field(None, description="Optional task description")
    category: str = Field(
        ..., min_length=1, max_length=100, description="Task category"
    )
    tags: Optional[list[str]] = Field(default_factory=list, description="Task tags")
    priority: TaskPriority = Field(
        default=TaskPriority.MEDIUM, description="Task priority"
    )
    due_date: Optional[datetime] = Field(None, description="Optional due date")


class TaskCreate(TaskBase):
    """Schema for creating a new task."""

    # All fields inherited from TaskBase
    # Status is automatically set to TODO by the model
    pass


class TaskUpdate(BaseModel):
    """Schema for updating an existing task."""

    title: Optional[str] = Field(
        None, min_length=1, max_length=255, description="Task title"
    )
    description: Optional[str] = Field(None, description="Task description")
    category: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Task category"
    )
    tags: Optional[list[str]] = Field(None, description="Task tags")
    priority: Optional[TaskPriority] = Field(None, description="Task priority")
    status: Optional[TaskStatus] = Field(None, description="Task status")
    due_date: Optional[datetime] = Field(None, description="Due date")


class TaskResponse(TaskBase):
    """Schema for task response (includes all fields)."""

    model_config = ConfigDict(from_attributes=True)

    id: str = Field(..., description="Task unique identifier")
    status: TaskStatus = Field(..., description="Current task status")
    created_at: datetime = Field(..., description="Task creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")

    @property
    def is_completed(self) -> bool:
        """Check if task is completed or cancelled."""
        return self.status in (TaskStatus.DONE, TaskStatus.CANCELLED)

    @property
    def is_overdue(self) -> bool:
        """Check if task is overdue."""
        if not self.due_date or self.is_completed:
            return False
        return datetime.utcnow() > self.due_date


class TaskSummary(BaseModel):
    """Summary schema for task lists and quick views."""

    model_config = ConfigDict(from_attributes=True)

    id: str = Field(..., description="Task unique identifier")
    title: str = Field(..., description="Task title")
    category: str = Field(..., description="Task category")
    priority: TaskPriority = Field(..., description="Task priority")
    status: TaskStatus = Field(..., description="Current task status")
    due_date: Optional[datetime] = Field(None, description="Due date")
    created_at: datetime = Field(..., description="Task creation timestamp")

    @property
    def is_overdue(self) -> bool:
        """Check if task is overdue."""
        if not self.due_date or self.status in (TaskStatus.DONE, TaskStatus.CANCELLED):
            return False
        return datetime.utcnow() > self.due_date
