"""Merge related commits into logical groups."""
 
from __future__ import annotations
 
from changelog_ai.models import Commit, CommitGroup, CommitType
 
 
class CommitMerger:
    """Group commits by type, optionally merging related ones."""
 
    def __init__(self, merge_related: bool = True, merge_threshold: float = 0.8) -> None:
        self.merge_related = merge_related
        self.merge_threshold = merge_threshold
 
    def group(self, commits: list[Commit]) -> list[CommitGroup]:
        """Return a list of CommitGroups ordered by display priority."""
        by_type: dict[CommitType, list[Commit]] = {}
        for commit in commits:
            ct = commit.commit_type or CommitType.UNKNOWN
            by_type.setdefault(ct, []).append(commit)
 
        # Ordering: breaking first, then feat, fix, etc.
        priority: list[CommitType] = [
            CommitType.BREAKING,
            CommitType.SECURITY,
            CommitType.FEAT,
            CommitType.FIX,
            CommitType.PERF,
            CommitType.DEPRECATE,
            CommitType.REFACTOR,
            CommitType.DOCS,
            CommitType.BUILD,
            CommitType.CI,
            CommitType.CHORE,
            CommitType.STYLE,
            CommitType.TEST,
            CommitType.REVERT,
            CommitType.UNKNOWN,
        ]
 
        groups: list[CommitGroup] = []
        for ct in priority:
            if ct in by_type:
                group_commits = sorted(
                    by_type[ct], key=lambda c: c.impact_score, reverse=True
                )
                groups.append(CommitGroup(commit_type=ct, commits=group_commits))
 
        # Handle any types not in priority list
        for ct, commits_list in by_type.items():
            if ct not in priority:
                groups.append(CommitGroup(commit_type=ct, commits=commits_list))
 
        return groups