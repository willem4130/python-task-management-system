"""Werkgroep Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator


class WerkgroepBase(BaseModel):
    """Base werkgroep schema."""

    name: str = Field(..., min_length=1, max_length=255)
    code: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    user_id: Optional[str] = None
    lead_id: Optional[str] = None
    objective: Optional[str] = None
    max_members: Optional[int] = None

    @field_validator("user_id", "lead_id", mode="before")
    @classmethod
    def validate_uuid_field(cls, v):
        """Validate UUID fields, allowing None or empty strings."""
        if v is None or v == "":
            return None
        if isinstance(v, str) and len(v) == 36:
            return v
        raise ValueError("Must be a valid UUID or None")


class WerkgroepCreate(WerkgroepBase):
    """Schema for creating werkgroep."""

    user_id: str = Field(..., description="User ID who owns this werkgroep")

    @field_validator("user_id", mode="before")
    @classmethod
    def validate_required_user_id(cls, v):
        """Validate required user_id field."""
        if v is None or v == "":
            raise ValueError("user_id is required")
        if isinstance(v, str) and len(v) == 36:
            return v
        raise ValueError("Must be a valid UUID")


class WerkgroepUpdate(BaseModel):
    """Schema for updating werkgroep."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = None
    lead_id: Optional[str] = None
    objective: Optional[str] = None
    max_members: Optional[int] = None
    is_active: Optional[bool] = None

    @field_validator("lead_id", mode="before")
    @classmethod
    def validate_uuid_field(cls, v):
        """Validate UUID fields, allowing None or empty strings."""
        if v is None or v == "":
            return None
        if isinstance(v, str) and len(v) == 36:
            return v
        raise ValueError("Must be a valid UUID or None")


class WerkgroepResponse(BaseModel):
    """Schema for werkgroep response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    name: str
    code: str
    description: Optional[str] = None
    lead_id: Optional[str] = None
    objective: Optional[str] = None
    max_members: Optional[int] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
