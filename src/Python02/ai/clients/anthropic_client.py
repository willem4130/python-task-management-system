"""Anthropic Claude client with async support."""

from anthropic import AsyncAnthropic  # type: ignore[import-not-found]
from typing import Optional
from ...core.config import settings
import logging

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Anthropic Claude client with error handling."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.anthropic_api_key
        if not self.api_key:
            raise ValueError(
                "Anthropic API key not found. Set ANTHROPIC_API_KEY environment variable."
            )

        self.client = AsyncAnthropic(api_key=self.api_key)

    async def chat_completion(
        self,
        messages: list[dict[str, str]],
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> str:
        """Get chat completion from Claude."""
        try:
            claude_messages = []
            system_message = None

            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    claude_messages.append(msg)

            response = await self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_message,
                messages=claude_messages,
            )

            return response.content[0].text
        except Exception as e:
            logger.error(f"Claude API error: {e}")
            raise
