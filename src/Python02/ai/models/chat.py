"""Chat message and response models."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone
from enum import Enum


class MessageRole(str, Enum):
    """Message role enumeration."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    """Individual chat message."""

    role: MessageRole
    content: str
    timestamp: Optional[datetime] = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class ChatResponse(BaseModel):
    """AI chat response."""

    message: str = Field(..., description="AI response message")
    model_used: str = Field(..., description="AI model used")
    provider: str = Field(..., description="AI provider used")
    error: bool = Field(False, description="Whether response is an error")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
