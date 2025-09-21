"""Chat agent using Anthropic Claude with type safety."""

from typing import Optional
from ...ai.clients.anthropic_client import ClaudeClient
from ...ai.models.chat import ChatMessage, ChatResponse
import logging

logger = logging.getLogger(__name__)


class ChatAgent:
    """Type-safe AI chat agent for conversations."""

    def __init__(
        self, provider: str = "anthropic", model: str = "claude-sonnet-4-20250514"
    ):
        self.provider = provider
        self.model = model
        self.client = ClaudeClient()

    async def chat(
        self, message: str, context: Optional[list[ChatMessage]] = None
    ) -> ChatResponse:
        """Process a chat message and return structured response."""
        try:
            # Build conversation context
            messages = []

            if context:
                for msg in context[-10:]:  # Last 10 messages
                    messages.append({"role": msg.role, "content": msg.content})

            # Add current message
            messages.append({"role": "user", "content": message})

            # Get AI response
            response_text = await self.client.chat_completion(
                messages=messages, model=self.model
            )

            return ChatResponse(
                message=response_text,
                model_used=self.model,
                provider=self.provider,
                error=False,
            )

        except Exception as e:
            logger.error(f"Chat failed: {e}")
            return ChatResponse(
                message=f"Error: {str(e)}",
                model_used=self.model,
                provider=self.provider,
                error=True,
            )
