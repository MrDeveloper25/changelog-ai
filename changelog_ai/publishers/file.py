"""Write the changelog to a file."""

from __future__ import annotations

from pathlib import Path
from typing import Literal


class FilePublisher:
    """Write formatted changelog content to a file on disk."""

    def __init__(
        self,
        path: str | Path = "CHANGELOG.md",
        mode: Literal["prepend", "overwrite", "append"] = "prepend",
    ) -> None:
        self.path = Path(path)
        self.mode = mode

    def publish(self, content: str) -> Path:
        if self.mode == "overwrite" or not self.path.exists():
            self.path.write_text(content, encoding="utf-8")
        elif self.mode == "prepend":
            existing = self.path.read_text(encoding="utf-8")
            new_text = content.rstrip("\n") + "\n\n" + existing
            self.path.write_text(new_text, encoding="utf-8")
        elif self.mode == "append":
            existing = self.path.read_text(encoding="utf-8")
            self.path.write_text(existing + "\n" + content, encoding="utf-8")
        return self.path

