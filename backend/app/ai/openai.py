"""
CodeLens - OpenAI Provider
OpenAI GPT implementation of the AIProvider interface.
"""

from typing import AsyncIterator, Dict, List, Optional, Any

import tiktoken
from openai import AsyncOpenAI

from app.core.config import settings
from app.core.exceptions import AIProviderError
from app.ai.provider import AIProvider, GenerationConfig, GenerationResult


class OpenAIProvider(AIProvider):
    """OpenAI GPT provider with async support.

    Supports chat completions with streaming and token counting.
    Automatically falls back to settings defaults for model/config.
    """

    def __init__(self, api_key: Optional[str] = None) -> None:
        """Initialize the OpenAI async client.

        Args:
            api_key: OpenAI API key. Defaults to settings.openai_api_key.
        """
        self._client = AsyncOpenAI(
            api_key=api_key or settings.openai_api_key,
        )
        self._default_model = settings.openai_model
        self._default_config = GenerationConfig(
            model=settings.openai_model,
            temperature=settings.openai_temperature,
            max_tokens=settings.openai_max_tokens,
        )

    @property
    def name(self) -> str:
        return "openai"

    def get_default_model(self) -> str:
        return self._default_model

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        config: Optional[GenerationConfig] = None,
    ) -> GenerationResult:
        """Generate a completion using OpenAI Chat Completions API.

        Args:
            system_prompt: System instructions.
            user_prompt: User message.
            config: Optional overrides for generation parameters.

        Returns:
            GenerationResult with content and usage stats.

        Raises:
            AIProviderError: On API errors, rate limits, or invalid responses.
        """
        cfg = config or self._default_config
        model = cfg.model or self._default_model

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            response = await self._client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=cfg.temperature,
                max_tokens=cfg.max_tokens,
                top_p=cfg.top_p,
                frequency_penalty=cfg.frequency_penalty,
                presence_penalty=cfg.presence_penalty,
                stop=cfg.stop_sequences,
                response_format=cfg.response_format,
            )
        except Exception as exc:
            raise AIProviderError(f"OpenAI API error: {exc}") from exc

        choice = response.choices[0]
        usage = response.usage

        return GenerationResult(
            content=choice.message.content or "",
            model=response.model,
            usage={
                "prompt_tokens": usage.prompt_tokens if usage else 0,
                "completion_tokens": usage.completion_tokens if usage else 0,
                "total_tokens": usage.total_tokens if usage else 0,
            },
            finish_reason=choice.finish_reason or "unknown",
            raw_response=response,
        )

    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        config: Optional[GenerationConfig] = None,
    ) -> AsyncIterator[str]:
        """Stream a completion token by token.

        Args:
            system_prompt: System instructions.
            user_prompt: User message.
            config: Optional overrides.

        Yields:
            Content tokens as strings.
        """
        cfg = config or self._default_config
        model = cfg.model or self._default_model

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            stream = await self._client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=cfg.temperature,
                max_tokens=cfg.max_tokens,
                top_p=cfg.top_p,
                stream=True,
            )
        except Exception as exc:
            raise AIProviderError(f"OpenAI streaming error: {exc}") from exc

        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    async def count_tokens(self, text: str, model: Optional[str] = None) -> int:
        """Count tokens using tiktoken.

        Args:
            text: Input text.
            model: Model to use for encoding. Defaults to configured model.

        Returns:
            Token count.
        """
        model_name = model or self._default_model
        try:
            encoding = tiktoken.encoding_for_model(model_name)
        except KeyError:
            # Fallback to cl100k_base for unknown models
            encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text))


# Register with factory
from app.ai.provider import AIProviderFactory
AIProviderFactory.register("openai", OpenAIProvider)
