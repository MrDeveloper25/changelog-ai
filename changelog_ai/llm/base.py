"""Abstract interface for LLM adapters."""
 
from __future__ import annotations
 
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
 
 
@dataclass
class LLMConfig:
    provider: str
    model: str
    api_key: Optional[str] = None
    temperature: float = 0.3
    max_tokens: int = 2048
    base_url: Optional[str] = None  # for Ollama / Azure
 
 
class LLMAdapter(ABC):
    """Base class for all LLM backends."""
 
    def __init__(self, config: LLMConfig) -> None:
        self.config = config
 
    @abstractmethod
    def complete(self, prompt: str, system: Optional[str] = None) -> str:
        """Send ``prompt`` to the model and return the text response."""
 
    def summarize_commits(self, prompt: str) -> str:
        """Wrapper with a changelog-specific system prompt."""
        system = (
            "You are an expert technical writer who creates clear, concise, "
            "and informative software changelogs. "
            "Focus on user impact. Avoid jargon. Be specific but brief. "
            "Use plain English. Do not repeat the commit messages verbatim."
        )
        return self.complete(prompt, system=system)
 