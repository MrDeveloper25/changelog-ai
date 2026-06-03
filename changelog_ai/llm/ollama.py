"""LLM adapter for local Ollama models."""
 
from __future__ import annotations
 
import json
from typing import Optional
 
import httpx
 
from changelog_ai.llm.base import LLMAdapter, LLMConfig
 
 
class OllamaAdapter(LLMAdapter):
    """Calls a local Ollama instance via its REST API."""
 
    DEFAULT_BASE_URL = "http://localhost:11434"
 
    def __init__(self, config: LLMConfig) -> None:
        super().__init__(config)
        self._base_url = (config.base_url or self.DEFAULT_BASE_URL).rstrip("/")
 
    def complete(self, prompt: str, system: Optional[str] = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
 
        payload = {
            "model": self.config.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.config.temperature,
                "num_predict": self.config.max_tokens,
            },
        }
 
        try:
            response = httpx.post(
                f"{self._base_url}/api/chat",
                json=payload,
                timeout=120.0,
            )
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"]
        except httpx.ConnectError:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self._base_url}. "
                "Make sure Ollama is running: https://ollama.ai"
            )