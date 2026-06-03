"""Score commits by their likely impact / user-facing importance."""
 
from __future__ import annotations
 
from changelog_ai.models import Commit, CommitType
 
# Base scores by commit type
_BASE_SCORES: dict[CommitType, float] = {
    CommitType.BREAKING: 1.0,
    CommitType.SECURITY: 0.95,
    CommitType.FEAT: 0.7,
    CommitType.FIX: 0.6,
    CommitType.PERF: 0.55,
    CommitType.DEPRECATE: 0.5,
    CommitType.REFACTOR: 0.35,
    CommitType.DOCS: 0.25,
    CommitType.TEST: 0.15,
    CommitType.CHORE: 0.1,
    CommitType.BUILD: 0.1,
    CommitType.CI: 0.05,
    CommitType.STYLE: 0.05,
    CommitType.REVERT: 0.4,
    CommitType.UNKNOWN: 0.2,
}
 
# File patterns that boost the score
_HIGH_IMPACT_PATTERNS = [
    "api/",
    "src/",
    ".py",
    ".ts",
    ".go",
    ".rs",
    "migrations/",
    "schema",
    "auth",
    "security",
    "payment",
    "billing",
]
 
_LOW_IMPACT_PATTERNS = [
    ".md",
    ".txt",
    ".yml",
    ".yaml",
    ".json",
    "test",
    "spec",
    "__tests__",
    ".lock",
    ".gitignore",
]
 
 
class CommitScorer:
    """Assign an impact score 0.0–1.0 to each commit."""
 
    def score_all(self, commits: list[Commit]) -> list[Commit]:
        for commit in commits:
            commit.impact_score = self._score(commit)
        return commits
 
    def _score(self, commit: Commit) -> float:
        base = _BASE_SCORES.get(commit.commit_type or CommitType.UNKNOWN, 0.2)
 
        if commit.is_breaking:
            base = max(base, 1.0)
 
        # Body/description bonus (more context = more signal)
        if commit.body and len(commit.body) > 30:
            base = min(base + 0.05, 1.0)
 
        # Diff-based adjustments
        if commit.diff:
            diff_bonus = self._diff_bonus(commit)
            base = min(base + diff_bonus, 1.0)
 
        return round(base, 3)
 
    def _diff_bonus(self, commit: Commit) -> float:
        if not commit.diff:
            return 0.0
 
        affected = [f.path for f in commit.diff.files]
        bonus = 0.0
 
        # Check for high-impact file patterns
        for path in affected:
            path_lower = path.lower()
            if any(p in path_lower for p in _HIGH_IMPACT_PATTERNS):
                bonus += 0.05
            if any(p in path_lower for p in _LOW_IMPACT_PATTERNS):
                bonus -= 0.03
 
        # Large diffs might mean something significant
        total_changes = commit.diff.total_changes
        if total_changes > 500:
            bonus += 0.1
        elif total_changes > 100:
            bonus += 0.05
 
        return max(-0.1, min(bonus, 0.2))
 