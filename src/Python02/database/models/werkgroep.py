"""Werkgroep (Workgroup) SQLAlchemy model for hierarchical task management."""

import uuid
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Text, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .project import Project
    from .task import Task
    from .user import User
    from .category import Category


class Werkgroep(Base):
    """Werkgroep model - belongs to user, contains categories and tasks."""

    __tablename__ = "werkgroepen"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True
    )

    # Foreign key to user
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    code: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True, index=True
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Lead person for this werkgroep
    lead_id: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    objective: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    max_members: Mapped[Optional[int]] = mapped_column(nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship(
        "User", foreign_keys=[user_id], back_populates="werkgroepen"
    )
    categories: Mapped[list["Category"]] = relationship(
        "Category", back_populates="werkgroep", cascade="all, delete-orphan"
    )
    tasks: Mapped[list["Task"]] = relationship(
        "Task", back_populates="werkgroep", cascade="all, delete-orphan"
    )
    lead: Mapped[Optional["User"]] = relationship(
        "User", foreign_keys=[lead_id], back_populates="led_werkgroepen"
    )

    # Computed property to access project through user
    @property
    def project(self) -> Optional["Project"]:
        """Get the project through the user relationship."""
        return self.user.project

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:
        """String representation of the Werkgroep model."""
        return f"<Werkgroep(id={self.id}, name='{self.name}', code='{self.code}')>"
