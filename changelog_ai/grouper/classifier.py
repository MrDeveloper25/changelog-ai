"""Classify and filter commits for changelog inclusion."""
 
from __future__ import annotations
 
import re
from typing import Optional
 
from changelog_ai.models import Commit, CommitType
 
# Default patterns for commits that should never appear in a changelog
DEFAULT_SKIP_PATTERNS: list[str] = [
    r"^chore\(deps\):",
    r"^chore\(release\):",
    r"^Merge (pull request|branch|remote)",
    r"^\[skip changelog\]",
    r"^wip:",
    r"^WIP:",
    r"^fixup!",
    r"^squash!",
]
 
# Types that are hidden unless they have an unusually high score
LOW_SIGNAL_TYPES: set[CommitType] = {
    CommitType.CHORE,
    CommitType.CI,
    CommitType.BUILD,
    CommitType.STYLE,
    CommitType.TEST,
    CommitType.UNKNOWN,
}
 
 
class CommitClassifier:
    """Decides which commits are worth showing and what section they belong to."""
 
    def __init__(
        self,
        skip_patterns: Optional[list[str]] = None,
        min_score: float = 0.2,
        include_low_signal: bool = False,
    ) -> None:
        patterns = skip_patterns if skip_patterns is not None else DEFAULT_SKIP_PATTERNS
        self._skip_re = [re.compile(p) for p in patterns]
        self.min_score = min_score
        self.include_low_signal = include_low_signal
 
    def should_include(self, commit: Commit) -> bool:
        """Return True if this commit should appear in the changelog."""
        if self._matches_skip_pattern(commit):
            return False
 
        if commit.impact_score < self.min_score:
            return False
 
        if not self.include_low_signal and commit.commit_type in LOW_SIGNAL_TYPES:
            # Still include if score is high enough (e.g., a big refactor)
            if commit.impact_score < 0.6:
                return False
 
        return True
 
    def _matches_skip_pattern(self, commit: Commit) -> bool:
        subject = commit.subject or commit.message
        return any(r.search(subject) for r in self._skip_re)
 
    def filter(self, commits: list[Commit]) -> list[Commit]:
        return [c for c in commits if self.should_include(c)]