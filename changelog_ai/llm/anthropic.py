"""LLM adapter for Anthropic Claude."""
 
from __future__ import annotations
 
import os
from typing import Optional
 
from changelog_ai.llm.base import LLMAdapter, LLMConfig
 
 
class AnthropicAdapter(LLMAdapter):
    """Calls the Anthropic Messages API."""
 
    def __init__(self, config: LLMConfig) -> None:
        super().__init__(config)
        try:
            import anthropic as _anthropic
        except ImportError:
            raise ImportError(
                "anthropic package not found. Install it with: pip install anthropic"
            )
 
        api_key = config.api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "Anthropic API key not found. Set ANTHROPIC_API_KEY or "
                "add api_key to changelog.config.toml."
            )
        self._client = _anthropic.Anthropic(api_key=api_key)
 
    def complete(self, prompt: str, system: Optional[str] = None) -> str:
        kwargs: dict = {
            "model": self.config.model,
            "max_tokens": self.config.max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            kwargs["system"] = system
 
        response = self._client.messages.create(**kwargs)
        return response.content[0].text
 