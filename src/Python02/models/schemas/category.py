"""Category Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator


class CategoryBase(BaseModel):
    """Base category schema."""

    name: str = Field(..., min_length=1, max_length=100)
    code: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    color: str = Field(default="#6B7280")
    icon: Optional[str] = None
    sort_order: int = Field(default=0)

    @field_validator("color", mode="before")
    @classmethod
    def validate_color(cls, v):
        """Validate hex color format."""
        if v is None or v == "":
            return "#6B7280"
        if isinstance(v, str) and len(v) == 7 and v.startswith("#"):
            return v
        raise ValueError("Color must be a valid hex color (e.g., #6B7280)")

    @field_validator("icon", mode="before")
    @classmethod
    def validate_icon(cls, v):
        """Validate icon field, allowing None or empty strings."""
        if v is None or v == "":
            return None
        if isinstance(v, str) and len(v) <= 50:
            return v
        raise ValueError("Icon must be 50 characters or less")


class CategoryCreate(CategoryBase):
    """Schema for creating category."""

    werkgroep_id: str = Field(..., description="Werkgroep ID this category belongs to")

    @field_validator("werkgroep_id", mode="before")
    @classmethod
    def validate_required_werkgroep_id(cls, v):
        """Validate required werkgroep_id field."""
        if v is None or v == "":
            raise ValueError("werkgroep_id is required")
        if isinstance(v, str) and len(v) == 36:
            return v
        raise ValueError("Must be a valid UUID")


class CategoryUpdate(BaseModel):
    """Schema for updating category."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None

    @field_validator("color", mode="before")
    @classmethod
    def validate_color(cls, v):
        """Validate hex color format."""
        if v is None or v == "":
            return None
        if isinstance(v, str) and len(v) == 7 and v.startswith("#"):
            return v
        raise ValueError("Color must be a valid hex color (e.g., #6B7280)")

    @field_validator("icon", mode="before")
    @classmethod
    def validate_icon(cls, v):
        """Validate icon field, allowing None or empty strings."""
        if v is None or v == "":
            return None
        if isinstance(v, str) and len(v) <= 50:
            return v
        raise ValueError("Icon must be 50 characters or less")


class CategoryResponse(BaseModel):
    """Schema for category response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    werkgroep_id: str
    name: str
    code: str
    description: Optional[str] = None
    color: str
    icon: Optional[str] = None
    sort_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
