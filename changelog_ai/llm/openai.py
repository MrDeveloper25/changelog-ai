"""LLM adapter for OpenAI and Azure OpenAI."""
 
from __future__ import annotations
 
import os
from typing import Optional
 
from changelog_ai.llm.base import LLMAdapter, LLMConfig
 
 
class OpenAIAdapter(LLMAdapter):
    """Calls the OpenAI Chat Completions API (also works with Azure OpenAI)."""
 
    def __init__(self, config: LLMConfig) -> None:
        super().__init__(config)
        try:
            from openai import OpenAI, AzureOpenAI
        except ImportError:
            raise ImportError(
                "openai package not found. Install it with: pip install openai"
            )
 
        api_key = config.api_key or os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OpenAI API key not found. Set OPENAI_API_KEY or add api_key to config."
            )
 
        if config.provider == "azure":
            self._client = AzureOpenAI(
                api_key=api_key,
                azure_endpoint=config.base_url or os.environ.get("AZURE_OPENAI_ENDPOINT", ""),
                api_version="2024-02-01",
            )
        else:
            self._client = OpenAI(api_key=api_key)
 
    def complete(self, prompt: str, system: Optional[str] = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
 
        response = self._client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )
        return response.choices[0].message.content or ""