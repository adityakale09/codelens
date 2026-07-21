"""
CodeLens - AI Provider Abstraction
Base class and interfaces for LLM providers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator, Dict, List, Optional, Any


@dataclass
class GenerationConfig:
    """Configuration for a single generation request."""
    model: Optional[str] = None
    temperature: float = 0.3
    max_tokens: int = 4096
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    stop_sequences: Optional[List[str]] = None
    response_format: Optional[Dict[str, Any]] = None  # e.g. {"type": "json_object"}


@dataclass
class GenerationResult:
    """Result of a generation request."""
    content: str
    model: str
    usage: Dict[str, int]  # {"prompt_tokens": N, "completion_tokens": M, "total_tokens": T}
    finish_reason: str
    raw_response: Optional[Any] = None


class AIProvider(ABC):
    """Abstract base class for LLM providers.

    All AI providers (OpenAI, Anthropic, local models) must implement
    this interface. This ensures the rest of the codebase is decoupled
    from any specific LLM vendor.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider display name."""
        pass

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        config: Optional[GenerationConfig] = None,
    ) -> GenerationResult:
        """Generate a completion from the LLM.

        Args:
            system_prompt: System-level instructions.
            user_prompt: User query or task description.
            config: Optional generation overrides.

        Returns:
            GenerationResult with content and metadata.

        Raises:
            AIProviderError: If the provider is unavailable or request fails.
        """
        pass

    @abstractmethod
    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        config: Optional[GenerationConfig] = None,
    ) -> AsyncIterator[str]:
        """Stream a completion from the LLM token by token.

        Args:
            system_prompt: System-level instructions.
            user_prompt: User query or task description.
            config: Optional generation overrides.

        Yields:
            Token strings as they are generated.
        """
        pass

    @abstractmethod
    async def count_tokens(self, text: str, model: Optional[str] = None) -> int:
        """Count tokens in a text string for the provider\'s tokenizer.

        Args:
            text: Input text.
            model: Specific model to use for tokenization.

        Returns:
            Token count.
        """
        pass

    @abstractmethod
    def get_default_model(self) -> str:
        """Return the default model identifier for this provider."""
        pass


class AIProviderFactory:
    """Factory for creating AI provider instances.

    Usage:
        provider = AIProviderFactory.create("openai")
        result = await provider.generate(...)
    """

    _providers: Dict[str, type] = {}

    @classmethod
    def register(cls, name: str, provider_class: type) -> None:
        """Register a provider class."""
        cls._providers[name.lower()] = provider_class

    @classmethod
    def create(cls, name: str, **kwargs: Any) -> AIProvider:
        """Create a provider instance by name.

        Args:
            name: Provider name (e.g., "openai").
            **kwargs: Provider-specific configuration.

        Returns:
            AIProvider instance.

        Raises:
            ValueError: If provider name is not registered.
        """
        provider_class = cls._providers.get(name.lower())
        if not provider_class:
            raise ValueError(
                f"Unknown provider '{name}'. "
                f"Available: {list(cls._providers.keys())}"
            )
        return provider_class(**kwargs)

    @classmethod
    def list_providers(cls) -> List[str]:
        """List registered provider names."""
        return list(cls._providers.keys())
