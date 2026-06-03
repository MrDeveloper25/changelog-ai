"""Render a ChangelogEntry as Markdown (Keep a Changelog spec)."""
 
from __future__ import annotations
 
from datetime import datetime
from typing import Optional
 
from changelog_ai.models import ChangelogEntry, CommitGroup, CommitType
 
 
class MarkdownFormatter:
    """Produces Markdown output following https://keepachangelog.com/"""
 
    def __init__(
        self,
        show_sha: bool = True,
        sha_length: int = 7,
        show_authors: bool = False,
        use_emoji: bool = True,
        repo_url: Optional[str] = None,
    ) -> None:
        self.show_sha = show_sha
        self.sha_length = sha_length
        self.show_authors = show_authors
        self.use_emoji = use_emoji
        self.repo_url = repo_url
 
    def render(self, entry: ChangelogEntry) -> str:
        lines: list[str] = []
 
        # Version header with compare link
        lines.append(self._version_header(entry))
        lines.append("")
 
        # Optional AI-generated intro
        if entry.intro:
            lines.append(f"> {entry.intro}")
            lines.append("")
 
        # Sections
        for group in entry.groups:
            if not group.commits:
                continue
            lines.append(self._section_header(group))
            lines.append("")
 
            # AI group summary
            if group.ai_summary:
                lines.append(f"_{group.ai_summary}_")
                lines.append("")
 
            for commit in group.commits:
                lines.append(self._commit_line(commit, entry.repo_url))
 
            lines.append("")
 
        return "\n".join(lines).rstrip() + "\n"
 
    def render_full_file(
        self, entries: list[ChangelogEntry], existing_content: str = ""
    ) -> str:
        """Render the complete CHANGELOG.md, prepending new entries."""
        header = (
            "# Changelog\n\n"
            "All notable changes to this project will be documented in this file.\n\n"
            "The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),\n"
            "and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).\n\n"
        )
        new_sections = "\n".join(self.render(e) for e in entries)
 
        # Strip existing header if present
        existing = existing_content
        if existing.startswith("# Changelog"):
            existing = existing[existing.find("\n## "):] if "\n## " in existing else ""
 
        return header + new_sections + existing.lstrip("\n")
 
    def _version_header(self, entry: ChangelogEntry) -> str:
        date_str = entry.date.strftime("%Y-%m-%d")
        version = entry.version
 
        if entry.repo_url and entry.from_tag and entry.to_tag:
            link = f"{entry.repo_url}/compare/{entry.from_tag.name}...{entry.to_tag.name}"
            return f"## [{version}]({link}) — {date_str}"
        return f"## [{version}] — {date_str}"
 
    def _section_header(self, group: CommitGroup) -> str:
        emoji = f"{group.emoji} " if self.use_emoji else ""
        return f"### {emoji}{group.heading}"
 
    def _commit_line(self, commit, repo_url: Optional[str]) -> str:
        sha = commit.sha[: self.sha_length]
        subject = commit.ai_summary or commit.subject or commit.message[:80]
 
        # Scope prefix
        scope_str = f"**{commit.scope}:** " if commit.scope else ""
 
        # SHA with optional link
        if self.show_sha:
            if repo_url:
                sha_str = f"([`{sha}`]({repo_url}/commit/{commit.sha})) "
            else:
                sha_str = f"(`{sha}`) "
        else:
            sha_str = ""
 
        # Author
        author_str = ""
        if self.show_authors:
            author_str = f" — _{commit.author.name}_"
 
        return f"- {sha_str}{scope_str}{subject}{author_str}"