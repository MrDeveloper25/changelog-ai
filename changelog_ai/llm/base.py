"""Abstract interface for LLM adapters."""
 
from __future__ import annotations
 
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
import os 
from typing import List, Dict, Any

def resolve_provider_chain(config: dict) -> List[Dict[str, Any]]:

    """
    Orden de prioridad dinamico en base a lo disponible en el entorno actual.
    Cadena ideal: Anthropic -> OpenAI -> Ollama Local
    """

    chain = []

    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")


    # 1. Priorizar segun variables de entorno explicitas
    if anthropic_key:
        chain.append({
            "provider": "anthropic",
            "model": config["llm"].get("model", "claude-haiku-4-5"),
            "api_key": anthropic_key,
            "temperature": config["llm"].get("temperature", 0.3)
        })


    if openai_key:
        chain.append({
            "provider": "openai",
            "model": "gpt-4o-mini",  # Fallback economico y veloz ideal para commits
            "api_key": openai_key,
            "temperature": config["llm"].get("temperature", 0.3)
        })
    # 2. Si no hay llaves detectadas, o de respaldo final, agregar Ollama Local siempre#
    base_url = config.get("llm", {}).get("ollama", {}).get("base_url", "http://localhost:11434")
    chain.append({
        "provider": "ollama",
        "model": "llama3",
        "base_url": base_url,
        "temperature": config["llm"].get("temperature", 0.3)
    })

    return chain

def execute_llm_with_recovery(commits: list, config: dict, prompt_render_func) -> str:
    """Iterate over the available string. If one fails, it degrades to the next automatically"""
    from changelog_ai.llm.anthropic import AnthropicAdapter
    from changelog_ai.llm.openai import OpenAIAdapter
    from changelog_ai.llm.ollama import OllamaAdapter

    provider_chain = resolve_provider_chain(config)


    # Renderizar el prompt una sola vez para todos los reintentos 
    prompt = prompt_render_func(commits)


    last_error = None
    for target_llm in provider_chain:
        try:
            provider_name = target_llm["provider"]

            #2. Mapear los datos de la cadena dinamica a la estructura formal de LLMConfig
            llm_config = LLMConfig(
                provider=provider_name,
                model=target_llm["model"],
                api_key=target_llm.get("api_key"),
                temperature=target_llm["temperature"],
                max_tokens=config["llm"].get("max_tokens", 2048),
                base_url=target_llm.get("base_url")
            )

            adapter: LLMAdapter
            if provider_name == "anthropic":
                adapter = AnthropicAdapter(llm_config)
            elif provider_name == "openai":
                adapter = OpenAIAdapter(llm_config)
                
            elif provider_name == "ollama":
                adapter = OllamaAdapter(llm_config)
            else:
                continue
            result = adapter.summarize_commits(prompt)
            return result
    
        except Exception as e:
            last_error = e
            print(f" The supplier '{target_llm['provider']}'  failure or not available. Trying fallback...")

    raise RuntimeError(f"All AI providers failed. Last mistake: {last_error}")
 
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
 