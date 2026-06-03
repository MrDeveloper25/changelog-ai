"""Parse raw git commits into structured Commit objects.
 
Supports the Conventional Commits specification:
https://www.conventionalcommits.org/
"""
 
from __future__ import annotations
 
import re
from typing import Optional
 
from changelog_ai.models import Commit, CommitType
 
# Matches:  type(scope)!: subject
#           type!: subject
#           type: subject
_CONVENTIONAL_RE = re.compile(
    r"^(?P<type>[a-zA-Z]+)"
    r"(?:\((?P<scope>[^)]+)\))?"
    r"(?P<breaking>!)?"
    r":\s*(?P<subject>.+)$",
    re.MULTILINE,
)
 
# Detects BREAKING CHANGE in footer
_BREAKING_FOOTER_RE = re.compile(r"^BREAKING[- ]CHANGE:", re.MULTILINE)
 
_TYPE_MAP: dict[str, CommitType] = {
    "feat": CommitType.FEAT,
    "feature": CommitType.FEAT,
    "fix": CommitType.FIX,
    "bugfix": CommitType.FIX,
    "hotfix": CommitType.FIX,
    "perf": CommitType.PERF,
    "performance": CommitType.PERF,
    "refactor": CommitType.REFACTOR,
    "refact": CommitType.REFACTOR,
    "docs": CommitType.DOCS,
    "doc": CommitType.DOCS,
    "style": CommitType.STYLE,
    "test": CommitType.TEST,
    "tests": CommitType.TEST,
    "chore": CommitType.CHORE,
    "ci": CommitType.CI,
    "cd": CommitType.CI,
    "build": CommitType.BUILD,
    "revert": CommitType.REVERT,
    "security": CommitType.SECURITY,
    "sec": CommitType.SECURITY,
    "deprecate": CommitType.DEPRECATE,
    "deprecated": CommitType.DEPRECATE,
    "breaking": CommitType.BREAKING,
}
 
 
class CommitParser:
    """Parse a list of raw Commit objects, populating type/scope/subject fields."""
 
    def parse_all(self, commits: list[Commit]) -> list[Commit]:
        for commit in commits:
            self._parse(commit)
        return commits
 
    def _parse(self, commit: Commit) -> None:
        subject_line = commit.message.split("\n")[0].strip()
 
        match = _CONVENTIONAL_RE.match(subject_line)
        if match:
            raw_type = match.group("type").lower()
            commit.commit_type = _TYPE_MAP.get(raw_type, CommitType.UNKNOWN)
            commit.scope = match.group("scope") or None
            commit.subject = match.group("subject").strip()
            commit.is_breaking = bool(match.group("breaking"))
        else:
            commit.commit_type = self._infer_type(subject_line)
            commit.subject = subject_line
 
        # Footer-based breaking change
        if _BREAKING_FOOTER_RE.search(commit.message):
            commit.is_breaking = True
 
        # Breaking changes get their own type for grouping
        if commit.is_breaking:
            commit.commit_type = CommitType.BREAKING
 
    def _infer_type(self, subject: str) -> CommitType:
        """Heuristic fallback for non-conventional commits."""
        lower = subject.lower()
        if any(w in lower for w in ("add", "implement", "introduce", "new", "create")):
            return CommitType.FEAT
        if any(w in lower for w in ("fix", "bug", "patch", "resolve", "correct")):
            return CommitType.FIX
        if any(w in lower for w in ("test", "spec", "coverage")):
            return CommitType.TEST
        if any(w in lower for w in ("doc", "readme", "comment", "docs")):
            return CommitType.DOCS
        if any(w in lower for w in ("refactor", "cleanup", "clean up", "reorganize")):
            return CommitType.REFACTOR
        if any(w in lower for w in ("chore", "bump", "update deps", "upgrade")):
            return CommitType.CHORE
        if any(w in lower for w in ("ci", "github actions", "workflow", "pipeline")):
            return CommitType.CI
        if any(w in lower for w in ("perf", "performance", "speed", "optim")):
            return CommitType.PERF
        if any(w in lower for w in ("security", "vuln", "cve", "auth")):
            return CommitType.SECURITY
        return CommitType.UNKNOWN
 