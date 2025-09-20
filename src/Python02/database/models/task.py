"""Task SQLAlchemy model for task management system."""

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional, Any

from sqlalchemy import String, Text, DateTime, JSON, Index, func
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class TaskPriority(str, Enum):
    """Task priority levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TaskStatus(str, Enum):
    """Task status states."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


class Task(Base):
    """Task model for storing task information."""

    __tablename__ = "tasks"

    # Primary key as UUID string for SQLite compatibility
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True
    )

    # Required fields
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    priority: Mapped[TaskPriority] = mapped_column(
        String(20), nullable=False, index=True
    )
    status: Mapped[TaskStatus] = mapped_column(
        String(20), nullable=False, default=TaskStatus.TODO, index=True
    )

    # Optional fields
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[Optional[list[str]]] = mapped_column(JSON, nullable=True, default=list)
    due_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Timestamp fields from BaseModel
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Indexes for efficient querying
    __table_args__ = (
        Index("idx_task_status_priority", "status", "priority"),
        Index("idx_task_category_status", "category", "status"),
        Index("idx_task_due_date_status", "due_date", "status"),
        Index("idx_task_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        """String representation of the Task model."""
        return f"<Task(id={self.id}, title='{self.title}', status={self.status.value})>"

    def mark_completed(self) -> None:
        """Mark task as completed and set completed_at timestamp."""
        self.status = TaskStatus.DONE
        self.completed_at = datetime.utcnow()

    def mark_cancelled(self) -> None:
        """Mark task as cancelled."""
        self.status = TaskStatus.CANCELLED
        self.completed_at = datetime.utcnow()

    @property
    def is_completed(self) -> bool:
        """Check if task is completed or cancelled."""
        return self.status in (TaskStatus.DONE, TaskStatus.CANCELLED)

    def to_dict(self) -> dict[str, Any]:
        """Convert model to dictionary."""
        return {
            column.name: getattr(self, column.name) for column in self.__table__.columns
        }
