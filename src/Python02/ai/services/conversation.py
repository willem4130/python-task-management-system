"""Conversation management service for AI interactions."""

import json
import uuid
from pathlib import Path
from typing import Any, Optional
from datetime import datetime, timezone
from ...ai.models.chat import ChatMessage, MessageRole
import logging

logger = logging.getLogger(__name__)


class ConversationService:
    """Manages AI conversation history and state."""

    def __init__(self, storage_path: str = "./conversations"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)

    async def start_conversation(
        self, user_id: Optional[str] = None, metadata: Optional[dict[str, Any]] = None
    ) -> str:
        """Start a new conversation and return conversation ID."""
        conversation_id = str(uuid.uuid4())

        conversation_data: dict[str, Any] = {
            "id": conversation_id,
            "user_id": user_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "metadata": metadata or {},
            "messages": [],
        }

        await self._save_conversation(conversation_id, conversation_data)
        logger.info(f"Started conversation: {conversation_id}")
        return conversation_id

    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> None:
        """Add a message to the conversation."""
        conversation = await self._load_conversation(conversation_id)
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found")

        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "metadata": metadata or {},
        }

        conversation["messages"].append(message)
        conversation["updated_at"] = datetime.now(timezone.utc).isoformat()

        await self._save_conversation(conversation_id, conversation)
        logger.debug(f"Added message to conversation {conversation_id}")

    async def get_conversation_history(
        self, conversation_id: str, limit: Optional[int] = None
    ) -> list[dict[str, Any]]:
        """Get conversation history."""
        conversation = await self._load_conversation(conversation_id)
        if not conversation:
            return []

        messages = conversation.get("messages", [])
        if limit:
            messages = messages[-limit:]

        return messages

    async def get_conversation_context(
        self, conversation_id: str, context_window: int = 10
    ) -> list[ChatMessage]:
        """Get recent conversation context as ChatMessage objects."""
        history = await self.get_conversation_history(conversation_id, context_window)

        context = []
        for msg in history:
            context.append(
                ChatMessage(
                    role=MessageRole(msg["role"]),
                    content=msg["content"],
                    timestamp=datetime.fromisoformat(msg["timestamp"]),
                )
            )

        return context

    async def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation."""
        file_path = self.storage_path / f"{conversation_id}.json"
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Deleted conversation: {conversation_id}")
            return True
        return False

    async def list_conversations(
        self, user_id: Optional[str] = None
    ) -> list[dict[str, Any]]:
        """List conversations, optionally filtered by user."""
        conversations = []

        for file_path in self.storage_path.glob("*.json"):
            try:
                conversation = await self._load_conversation(file_path.stem)
                if conversation:
                    if user_id is None or conversation.get("user_id") == user_id:
                        # Return summary without full message history
                        summary = {
                            "id": conversation["id"],
                            "user_id": conversation.get("user_id"),
                            "created_at": conversation["created_at"],
                            "updated_at": conversation["updated_at"],
                            "message_count": len(conversation.get("messages", [])),
                            "metadata": conversation.get("metadata", {}),
                        }
                        conversations.append(summary)
            except Exception as e:
                logger.error(f"Error loading conversation {file_path.stem}: {e}")

        # Sort by updated_at descending
        conversations.sort(key=lambda x: x["updated_at"], reverse=True)
        return conversations

    async def _load_conversation(
        self, conversation_id: str
    ) -> Optional[dict[str, Any]]:
        """Load conversation from file."""
        file_path = self.storage_path / f"{conversation_id}.json"

        if not file_path.exists():
            return None

        try:
            with open(file_path, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading conversation {conversation_id}: {e}")
            return None

    async def _save_conversation(
        self, conversation_id: str, conversation_data: dict[str, Any]
    ) -> None:
        """Save conversation to file."""
        file_path = self.storage_path / f"{conversation_id}.json"

        try:
            with open(file_path, "w") as f:
                json.dump(conversation_data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving conversation {conversation_id}: {e}")
            raise
