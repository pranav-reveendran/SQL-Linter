"""AI provider implementations."""

from abc import ABC, abstractmethod
from typing import Optional
import os


class AIProvider(ABC):
    """Base class for AI providers."""

    @abstractmethod
    def generate_suggestion(self, prompt: str, max_tokens: int = 500) -> str:
        """Generate a suggestion based on the prompt."""
        pass


class OpenAIProvider(AIProvider):
    """OpenAI API provider."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4-turbo-preview") -> None:
        """
        Initialize OpenAI provider.

        Args:
            api_key: OpenAI API key (uses env var if None)
            model: Model name to use
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self._client = None

    @property
    def client(self):
        """Lazy load OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI

                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package not installed. Install with: pip install openai")
        return self._client

    def generate_suggestion(self, prompt: str, max_tokens: int = 500) -> str:
        """Generate suggestion using OpenAI."""
        if not self.api_key:
            return "AI suggestions unavailable: No API key configured"

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert SQL optimization assistant. Provide concise, actionable suggestions.",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=max_tokens,
                temperature=0.3,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"AI suggestion error: {str(e)}"


class AnthropicProvider(AIProvider):
    """Anthropic Claude API provider."""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-sonnet-20240229") -> None:
        """
        Initialize Anthropic provider.

        Args:
            api_key: Anthropic API key (uses env var if None)
            model: Model name to use
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        self._client = None

    @property
    def client(self):
        """Lazy load Anthropic client."""
        if self._client is None:
            try:
                from anthropic import Anthropic

                self._client = Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "anthropic package not installed. Install with: pip install anthropic"
                )
        return self._client

    def generate_suggestion(self, prompt: str, max_tokens: int = 500) -> str:
        """Generate suggestion using Anthropic Claude."""
        if not self.api_key:
            return "AI suggestions unavailable: No API key configured"

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system="You are an expert SQL optimization assistant. Provide concise, actionable suggestions.",
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text.strip()
        except Exception as e:
            return f"AI suggestion error: {str(e)}"


class MockProvider(AIProvider):
    """Mock provider for testing."""

    def generate_suggestion(self, prompt: str, max_tokens: int = 500) -> str:
        """Return a mock suggestion."""
        return "This is a mock AI suggestion for testing purposes."
