"""Project SQLAlchemy model for hierarchical task management."""

import uuid
from datetime import datetime, date
from typing import Optional, TYPE_CHECKING
from enum import Enum

from sqlalchemy import String, Text, DateTime, Boolean, ForeignKey, Date, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .organization import Organization
    from .werkgroep import Werkgroep
    from .user import User


class ProjectStatus(str, Enum):
    """Project status states."""

    PLANNING = "planning"
    ACTIVE = "active"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Project(Base):
    """Project model - belongs to organization, contains werkgroepen."""

    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True
    )

    # Foreign key to organization
    organization_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    code: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True, index=True
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[ProjectStatus] = mapped_column(
        String(20), nullable=False, default=ProjectStatus.PLANNING, index=True
    )
    budget: Mapped[Optional[float]] = mapped_column(nullable=True)
    start_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship(
        "Organization", back_populates="projects"
    )
    users: Mapped[list["User"]] = relationship(
        "User", back_populates="project", cascade="all, delete-orphan"
    )

    # Computed property to access werkgroepen through users
    @property
    def werkgroepen(self) -> list["Werkgroep"]:
        """Get all werkgroepen from all users in this project."""
        werkgroepen = []
        for user in self.users:
            werkgroepen.extend(user.werkgroepen)
        return werkgroepen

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
        """String representation of the Project model."""
        return f"<Project(id={self.id}, name='{self.name}', code='{self.code}', status={self.status.value})>"
