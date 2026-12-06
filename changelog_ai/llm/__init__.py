"""LLM adapters, configuration and cache."""

from __future__ import annotations

from changelog_ai.llm.base import LLMAdapter, LLMConfig
from changelog_ai.llm.cache import LLMCache

__all__ = ["LLMAdapter", "LLMCache", "LLMConfig", "get_adapter"]


def get_adapter(config: LLMConfig) -> LLMAdapter:
    """Return the adapter for ``config.provider``."""
    provider = config.provider.lower()

    if provider == "anthropic":
        from changelog_ai.llm.anthropic import AnthropicAdapter

        return AnthropicAdapter(config)
    if provider in ("openai", "azure"):
        from changelog_ai.llm.openai import OpenAIAdapter

        return OpenAIAdapter(config)
    if provider == "ollama":
        from changelog_ai.llm.ollama import OllamaAdapter

        return OllamaAdapter(config)

    raise ValueError(
        f"Unknown LLM provider '{config.provider}'. "
        "Use one of: anthropic, openai, azure, ollama."
    )
