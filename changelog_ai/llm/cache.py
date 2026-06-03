"""Disk cache to avoid re-processing unchanged commits."""
 
from __future__ import annotations
 
import hashlib
import json
import logging
from pathlib import Path
from typing import Optional
 
logger = logging.getLogger(__name__)
 
_CACHE_VERSION = "v1"
 
 
class LLMCache:
    """Simple file-based cache keyed on a hash of the prompt."""
 
    def __init__(self, cache_dir: str | Path = ".changelog-ai-cache") -> None:
        self._dir = Path(cache_dir) / _CACHE_VERSION
        self._dir.mkdir(parents=True, exist_ok=True)
 
    def _key(self, prompt: str, model: str) -> str:
        content = f"{model}::{prompt}"
        return hashlib.sha256(content.encode()).hexdigest()
 
    def get(self, prompt: str, model: str) -> Optional[str]:
        path = self._dir / self._key(prompt, model)
        if path.exists():
            try:
                data = json.loads(path.read_text())
                return data.get("response")
            except Exception as exc:
                logger.debug("Cache read error: %s", exc)
        return None
 
    def set(self, prompt: str, model: str, response: str) -> None:
        path = self._dir / self._key(prompt, model)
        try:
            path.write_text(json.dumps({"response": response}))
        except Exception as exc:
            logger.debug("Cache write error: %s", exc)
 
    def invalidate(self, prompt: str, model: str) -> None:
        path = self._dir / self._key(prompt, model)
        if path.exists():
            path.unlink()
 
    def clear(self) -> int:
        count = 0
        for f in self._dir.glob("*"):
            f.unlink()
            count += 1
        return count