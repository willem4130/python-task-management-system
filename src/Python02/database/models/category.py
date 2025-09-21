"""Category SQLAlchemy model for task categorization."""

import uuid
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Text, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .task import Task
    from .werkgroep import Werkgroep


class Category(Base):
    """Category model for task categorization."""

    __tablename__ = "categories"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True
    )

    # Foreign key to werkgroep
    werkgroep_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("werkgroepen.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    code: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True, index=True
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    color: Mapped[str] = mapped_column(
        String(7), nullable=False, default="#6B7280"
    )  # Hex color
    icon: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True
    )  # Icon class name
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Sort order for UI display
    sort_order: Mapped[int] = mapped_column(default=0, nullable=False)

    # Relationships
    werkgroep: Mapped["Werkgroep"] = relationship(
        "Werkgroep", back_populates="categories"
    )
    tasks: Mapped[list["Task"]] = relationship("Task", back_populates="category")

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
        """String representation of the Category model."""
        return f"<Category(id={self.id}, name='{self.name}', code='{self.code}')>"
