"""Render a ChangelogEntry as JSON for external integrations."""
 
from __future__ import annotations
 
import json
from typing import Any
 
from changelog_ai.models import ChangelogEntry
 
 
class JsonFormatter:
    """Serialise a ChangelogEntry to JSON."""
 
    def __init__(self, indent: int = 2) -> None:
        self.indent = indent
 
    def render(self, entry: ChangelogEntry) -> str:
        return json.dumps(self._entry_dict(entry), indent=self.indent, default=str)
 
    def render_list(self, entries: list[ChangelogEntry]) -> str:
        return json.dumps(
            [self._entry_dict(e) for e in entries],
            indent=self.indent,
            default=str,
        )
 
    def _entry_dict(self, entry: ChangelogEntry) -> dict[str, Any]:
        return {
            "version": entry.version,
            "date": entry.date.isoformat(),
            "intro": entry.intro,
            "repo_url": entry.repo_url,
            "groups": [
                {
                    "type": group.commit_type.value,
                    "heading": group.heading,
                    "ai_summary": group.ai_summary,
                    "commits": [
                        {
                            "sha": c.sha,
                            "short_sha": c.short_sha,
                            "subject": c.subject,
                            "ai_summary": c.ai_summary,
                            "scope": c.scope,
                            "author": c.author.name,
                            "timestamp": c.timestamp.isoformat(),
                            "impact_score": c.impact_score,
                            "is_breaking": c.is_breaking,
                        }
                        for c in group.commits
                    ],
                }
                for group in entry.groups
            ],
        }