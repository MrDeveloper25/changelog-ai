"""Read commits, tags, and diffs from a git repository."""
 
from __future__ import annotations
 
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
 
import git
from git import Repo, TagReference
 
from changelog_ai.models import Author, Commit, Diff, FileStat, Tag
 
logger = logging.getLogger(__name__)
 
 
class GitReader:
    """High-level interface for reading a git repository."""
 
    def __init__(self, repo_path: str | Path = ".") -> None:
        self.repo_path = Path(repo_path).resolve()
        try:
            self.repo = Repo(self.repo_path, search_parent_directories=True)
        except git.InvalidGitRepositoryError:
            raise ValueError(f"No git repository found at {self.repo_path}")
 
    # ------------------------------------------------------------------
    # Tags
    # ------------------------------------------------------------------
 
    def get_tags(self) -> list[Tag]:
        """Return all tags sorted newest → oldest."""
        tags: list[Tag] = []
        for ref in self.repo.tags:
            try:
                tag = self._convert_tag(ref)
                tags.append(tag)
            except Exception as exc:
                logger.debug("Skipping tag %s: %s", ref.name, exc)
        tags.sort(key=lambda t: t.timestamp, reverse=True)
        return tags
 
    def get_latest_tag(self) -> Optional[Tag]:
        tags = self.get_tags()
        return tags[0] if tags else None
 
    def _convert_tag(self, ref: TagReference) -> Tag:
        # Annotated vs lightweight tags
        if hasattr(ref.tag, "tagged_date"):
            ts = datetime.fromtimestamp(ref.tag.tagged_date, tz=timezone.utc)
            msg: Optional[str] = ref.tag.message.strip() if ref.tag.message else None
            sha = ref.tag.hexsha
        else:
            commit = ref.commit
            ts = datetime.fromtimestamp(commit.committed_date, tz=timezone.utc)
            msg = None
            sha = commit.hexsha
 
        is_semver = ref.name.lstrip("v").replace(".", "").replace("-", "").isdigit()
        return Tag(name=ref.name, sha=sha, timestamp=ts, message=msg, is_semver=is_semver)
 
    # ------------------------------------------------------------------
    # Commits
    # ------------------------------------------------------------------
 
    def get_commits(
        self,
        since: Optional[str] = None,
        until: Optional[str] = None,
        max_count: int = 500,
        include_diff: bool = True,
    ) -> list[Commit]:
        """Return commits in the range (since, until], newest first.
 
        ``since`` and ``until`` can be a tag name, commit SHA, or ISO date string.
        """
        rev_range = self._build_rev_range(since, until)
        logger.debug("Reading commits: %s (max %d)", rev_range or "HEAD", max_count)
 
        raw_commits = list(
            self.repo.iter_commits(rev_range, max_count=max_count)
        )
 
        commits: list[Commit] = []
        for raw in raw_commits:
            try:
                diff = self._read_diff(raw) if include_diff else None
                commits.append(self._convert_commit(raw, diff))
            except Exception as exc:
                logger.debug("Skipping commit %s: %s", raw.hexsha[:7], exc)
 
        return commits
 
    def _build_rev_range(
        self, since: Optional[str], until: Optional[str]
    ) -> Optional[str]:
        if since and until:
            return f"{since}..{until}"
        if since:
            return f"{since}..HEAD"
        if until:
            return until
        return None
 
    def _convert_commit(self, raw: git.Commit, diff: Optional[Diff]) -> Commit:
        ts = datetime.fromtimestamp(raw.committed_date, tz=timezone.utc)
        author = Author(name=raw.author.name or "", email=raw.author.email or "")
        message = raw.message.strip()
        subject = message.split("\n")[0] if "\n" in message else message
        body_lines = message.split("\n")[2:] if "\n" in message else []
        body = "\n".join(body_lines).strip()
 
        return Commit(
            sha=raw.hexsha,
            short_sha=raw.hexsha[:7],
            message=message,
            author=author,
            timestamp=ts,
            diff=diff,
            subject=subject,
            body=body,
        )
 
    def _read_diff(self, raw: git.Commit) -> Diff:
        stats = raw.stats
        files: list[FileStat] = []
        for path, info in stats.files.items():
            files.append(
                FileStat(
                    path=path,
                    insertions=info.get("insertions", 0),
                    deletions=info.get("deletions", 0),
                )
            )
        return Diff(
            files=files,
            total_insertions=stats.total.get("insertions", 0),
            total_deletions=stats.total.get("deletions", 0),
        )
 
    # ------------------------------------------------------------------
    # Repo metadata
    # ------------------------------------------------------------------
 
    def get_remote_url(self) -> Optional[str]:
        """Return the origin remote URL, or None."""
 
        try:
            origin = self.repo.remote("origin")
            url = origin.url
            # Normalise SSH → HTTPS
            if url.startswith("git@github.com:"):
                url = url.replace("git@github.com:", "https://github.com/").rstrip(".git")
            return url.rstrip(".git")
        except Exception:
            return None
 
    def get_current_branch(self) -> str:
        try:
            return self.repo.active_branch.name
        except TypeError:
            return "HEAD"
 
    def is_dirty(self) -> bool:
        return self.repo.is_dirty()
 