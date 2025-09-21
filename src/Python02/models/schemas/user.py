"""User Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, ConfigDict, field_validator


class UserBase(BaseModel):
    """Base user schema."""

    username: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    job_title: Optional[str] = Field(None, max_length=100)
    project_id: Optional[str] = None
    department_id: Optional[str] = None
    notes: Optional[str] = None

    @field_validator("project_id", "department_id", mode="before")
    @classmethod
    def validate_uuid_field(cls, v):
        """Validate UUID fields, allowing None or empty strings."""
        if v is None or v == "":
            return None
        if isinstance(v, str) and len(v) == 36:
            return v
        raise ValueError("Must be a valid UUID or None")


class UserCreate(UserBase):
    """Schema for creating user."""

    pass


class UserUpdate(BaseModel):
    """Schema for updating user."""

    username: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=50)
    mobile: Optional[str] = Field(None, max_length=50)
    job_title: Optional[str] = Field(None, max_length=100)
    project_id: Optional[str] = None
    department_id: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None

    @field_validator("project_id", "department_id", mode="before")
    @classmethod
    def validate_uuid_field(cls, v):
        """Validate UUID fields, allowing None or empty strings."""
        if v is None or v == "":
            return None
        if isinstance(v, str) and len(v) == 36:
            return v
        raise ValueError("Must be a valid UUID or None")


class UserResponse(BaseModel):
    """Schema for user response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    username: Optional[str] = None
    email: Optional[str] = None
    first_name: str
    last_name: str
    full_name: str
    phone: Optional[str] = None
    mobile: Optional[str] = None
    job_title: Optional[str] = None
    project_id: Optional[str] = None
    department_id: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
