"""Shared commit fixtures for tests."""
 
from datetime import datetime, timezone
from changelog_ai.models import Author, Commit, CommitType, Diff, FileStat
 
_NOW = datetime(2024, 6, 1, tzinfo=timezone.utc)
_AUTHOR = Author(name="Ada Lovelace", email="ada@example.com")
 
 
def make_commit(
    sha: str = "abc1234" * 5,
    subject: str = "feat: add new feature",
    commit_type: CommitType = CommitType.FEAT,
    score: float = 0.7,
    scope: str | None = None,
    is_breaking: bool = False,
    body: str = "",
) -> Commit:
    sha = (sha * 10)[:40]
    return Commit(
        sha=sha,
        short_sha=sha[:7],
        message=subject,
        author=_AUTHOR,
        timestamp=_NOW,
        commit_type=commit_type,
        subject=subject,
        body=body,
        scope=scope,
        is_breaking=is_breaking,
        impact_score=score,
    )
 
 
FEAT_COMMIT = make_commit("aaa", "feat(auth): add OAuth2 login", CommitType.FEAT, 0.75, "auth")
FIX_COMMIT = make_commit("bbb", "fix(api): handle null response", CommitType.FIX, 0.6, "api")
BREAKING_COMMIT = make_commit("ccc", "feat!: remove deprecated endpoints", CommitType.BREAKING, 1.0, is_breaking=True)
CHORE_COMMIT = make_commit("ddd", "chore(deps): bump lodash", CommitType.CHORE, 0.1)
DOCS_COMMIT = make_commit("eee", "docs: update README", CommitType.DOCS, 0.25)
SKIP_COMMIT = make_commit("fff", "[skip changelog] ci fix", CommitType.CI, 0.05)
PERF_COMMIT = make_commit("ggg", "perf(db): optimize query planner", CommitType.PERF, 0.6, "db")