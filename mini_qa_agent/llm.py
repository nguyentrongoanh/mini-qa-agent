"""
Provider-agnostic LLM wrapper.
Supports OpenAI and Anthropic providers.
"""
import os
from typing import Optional, Literal

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None


ProviderType = Literal["openai", "anthropic"]


class LLMClient:
    """
    A simple, provider-agnostic wrapper for LLM completion calls.
    Automatically detects which provider to use based on environment variables.
    """

    def __init__(
        self,
        provider: Optional[ProviderType] = None,
        model: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """
        Initialize the LLM client.

        Args:
            provider: "openai" or "anthropic". Auto-detected if None.
            model: Model name. Uses defaults if None.
            api_key: API key. Uses environment variables if None.
        """
        self.provider = provider or self._detect_provider()
        self.api_key = api_key or self._get_api_key()

        # Set default models
        if model:
            self.model = model
        elif self.provider == "openai":
            self.model = "gpt-4-turbo-preview"
        elif self.provider == "anthropic":
            self.model = "claude-3-5-sonnet-20241022"
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

        # Initialize client
        if self.provider == "openai":
            if OpenAI is None:
                raise ImportError("openai package not installed. Run: pip install openai")
            self.client = OpenAI(api_key=self.api_key)
        elif self.provider == "anthropic":
            if Anthropic is None:
                raise ImportError("anthropic package not installed. Run: pip install anthropic")
            self.client = Anthropic(api_key=self.api_key)

    def _detect_provider(self) -> ProviderType:
        """Auto-detect provider from environment variables."""
        if os.getenv("OPENAI_API_KEY"):
            return "openai"
        elif os.getenv("ANTHROPIC_API_KEY"):
            return "anthropic"
        else:
            raise ValueError(
                "No API key found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY environment variable."
            )

    def _get_api_key(self) -> str:
        """Get API key for the selected provider."""
        if self.provider == "openai":
            key = os.getenv("OPENAI_API_KEY")
            if not key:
                raise ValueError("OPENAI_API_KEY not set")
        elif self.provider == "anthropic":
            key = os.getenv("ANTHROPIC_API_KEY")
            if not key:
                raise ValueError("ANTHROPIC_API_KEY not set")
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
        return key

    def complete(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024
    ) -> str:
        """
        Get a completion from the LLM.

        Args:
            prompt: The user prompt
            system: Optional system prompt
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response

        Returns:
            The LLM's response text
        """
        if self.provider == "openai":
            return self._complete_openai(prompt, system, temperature, max_tokens)
        elif self.provider == "anthropic":
            return self._complete_anthropic(prompt, system, temperature, max_tokens)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

    def _complete_openai(
        self,
        prompt: str,
        system: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """OpenAI completion."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content

    def _complete_anthropic(
        self,
        prompt: str,
        system: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Anthropic completion."""
        kwargs = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        if system:
            kwargs["system"] = system

        response = self.client.messages.create(**kwargs)
        return response.content[0].text


def llm_complete(
    prompt: str,
    system: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 1024,
    provider: Optional[ProviderType] = None,
    model: Optional[str] = None
) -> str:
    """
    Convenience function for one-off LLM completions.

    Args:
        prompt: The user prompt
        system: Optional system prompt
        temperature: Sampling temperature (0-1)
        max_tokens: Maximum tokens in response
        provider: "openai" or "anthropic" (auto-detected if None)
        model: Model name (uses defaults if None)

    Returns:
        The LLM's response text
    """
    client = LLMClient(provider=provider, model=model)
    return client.complete(prompt, system, temperature, max_tokens)
