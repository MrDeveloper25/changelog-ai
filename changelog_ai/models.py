"""Core data models for changelog-ai."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class CommitType(str, Enum):
    """Conventional commit types extended with changelog-ai extras."""

    FEAT = "feat"
    FIX = "fix"
    BREAKING = "breaking"
    PERF = "perf"
    REFACTOR = "refactor"
    DOCS = "docs"
    STYLE = "style"
    TEST = "test"
    CHORE = "chore"
    CI = "ci"
    BUILD = "build"
    REVERT = "revert"
    SECURITY = "security"
    DEPRECATE = "deprecate"
    UNKNOWN = "unknown"


# Emoji mapping for formatted output
COMMIT_TYPE_EMOJI: dict[CommitType, str] = {
    CommitType.FEAT: "✨",
    CommitType.FIX: "🐛",
    CommitType.BREAKING: "💥",
    CommitType.PERF: "⚡",
    CommitType.REFACTOR: "♻️",
    CommitType.DOCS: "📝",
    CommitType.STYLE: "🎨",
    CommitType.TEST: "🧪",
    CommitType.CHORE: "🔧",
    CommitType.CI: "🤖",
    CommitType.BUILD: "📦",
    CommitType.REVERT: "⏪",
    CommitType.SECURITY: "🔒",
    CommitType.DEPRECATE: "⚠️",
    CommitType.UNKNOWN: "📌",
}

# Human-readable section headings
COMMIT_TYPE_HEADING: dict[CommitType, str] = {
    CommitType.FEAT: "New Features",
    CommitType.FIX: "Bug Fixes",
    CommitType.BREAKING: "Breaking Changes",
    CommitType.PERF: "Performance Improvements",
    CommitType.REFACTOR: "Code Refactoring",
    CommitType.DOCS: "Documentation",
    CommitType.STYLE: "Styling",
    CommitType.TEST: "Tests",
    CommitType.CHORE: "Chores",
    CommitType.CI: "CI/CD",
    CommitType.BUILD: "Build System",
    CommitType.REVERT: "Reverts",
    CommitType.SECURITY: "Security",
    CommitType.DEPRECATE: "Deprecations",
    CommitType.UNKNOWN: "Other Changes",
}


@dataclass
class Author:
    name: str
    email: str

    def __str__(self) -> str:
        return self.name


@dataclass
class FileStat:
    path: str
    insertions: int = 0
    deletions: int = 0
    is_new: bool = False
    is_deleted: bool = False
    is_renamed: bool = False
    old_path: Optional[str] = None

    @property
    def changes(self) -> int:
        return self.insertions + self.deletions


@dataclass
class Diff:
    """Represents the diff associated with a commit."""

    files: list[FileStat] = field(default_factory=list)
    total_insertions: int = 0
    total_deletions: int = 0

    @property
    def total_changes(self) -> int:
        return self.total_insertions + self.total_deletions

    @property
    def affected_paths(self) -> list[str]:
        return [f.path for f in self.files]


@dataclass
class Commit:
    """Represents a single git commit."""

    sha: str
    short_sha: str
    message: str
    author: Author
    timestamp: datetime
    diff: Optional[Diff] = None

    # Parsed conventional-commit fields (populated by parser)
    commit_type: Optional[CommitType] = None
    scope: Optional[str] = None
    subject: str = ""
    body: str = ""
    footer: str = ""
    is_breaking: bool = False

    # Populated by grouper
    impact_score: float = 0.0
    group_id: Optional[str] = None

    # Populated by LLM
    ai_summary: Optional[str] = None
    ai_details: Optional[str] = None

    def short(self, length: int = 7) -> str:
        return self.sha[:length]

    def __str__(self) -> str:
        return f"[{self.short()}] {self.subject or self.message[:72]}"


@dataclass
class Tag:
    """Represents a git tag / release."""

    name: str
    sha: str
    timestamp: datetime
    message: Optional[str] = None
    is_semver: bool = False

    def __str__(self) -> str:
        return self.name


@dataclass
class CommitGroup:
    """A logical grouping of related commits for one changelog section."""

    commit_type: CommitType
    commits: list[Commit] = field(default_factory=list)
    ai_summary: Optional[str] = None

    @property
    def heading(self) -> str:
        return COMMIT_TYPE_HEADING[self.commit_type]

    @property
    def emoji(self) -> str:
        return COMMIT_TYPE_EMOJI[self.commit_type]


@dataclass
class ChangelogEntry:
    """A complete changelog entry for a version / date range."""

    version: str
    date: datetime
    groups: list[CommitGroup] = field(default_factory=list)
    intro: Optional[str] = None
    repo_url: Optional[str] = None

    from_tag: Optional[Tag] = None
    to_tag: Optional[Tag] = None
    all_commits: list[Commit] = field(default_factory=list)
