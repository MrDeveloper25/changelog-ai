"""Snapshot tests for MarkdownFormatter."""
 
import pytest
from datetime import datetime, timezone
 
from changelog_ai.formatter.markdown import MarkdownFormatter
from changelog_ai.models import ChangelogEntry, CommitGroup, CommitType
from tests.fixtures.mock_commits import FEAT_COMMIT, FIX_COMMIT, BREAKING_COMMIT
 
 
@pytest.fixture
def entry():
    groups = [
        CommitGroup(
            commit_type=CommitType.BREAKING,
            commits=[BREAKING_COMMIT],
            ai_summary="Removed deprecated v1 API endpoints.",
        ),
        CommitGroup(
            commit_type=CommitType.FEAT,
            commits=[FEAT_COMMIT],
            ai_summary="OAuth2 login is now supported.",
        ),
        CommitGroup(
            commit_type=CommitType.FIX,
            commits=[FIX_COMMIT],
            ai_summary="Fixed null response handling in the API layer.",
        ),
    ]
    return ChangelogEntry(
        version="v2.0.0",
        date=datetime(2024, 6, 1, tzinfo=timezone.utc),
        groups=groups,
        intro="This release introduces breaking changes and major new features.",
        repo_url="https://github.com/example/myrepo",
    )
 
 
@pytest.fixture
def formatter():
    return MarkdownFormatter(
        show_sha=True,
        sha_length=7,
        show_authors=False,
        use_emoji=True,
        repo_url="https://github.com/example/myrepo",
    )
 
 
class TestMarkdownRenderer:
    def test_contains_version(self, formatter, entry):
        md = formatter.render(entry)
        assert "v2.0.0" in md
 
    def test_contains_date(self, formatter, entry):
        md = formatter.render(entry)
        assert "2024-06-01" in md
 
    def test_contains_intro(self, formatter, entry):
        md = formatter.render(entry)
        assert entry.intro in md
 
    def test_section_headings(self, formatter, entry):
        md = formatter.render(entry)
        assert "Breaking Changes" in md
        assert "New Features" in md
        assert "Bug Fixes" in md
 
    def test_ai_summaries(self, formatter, entry):
        md = formatter.render(entry)
        assert "Removed deprecated v1 API endpoints." in md
        assert "OAuth2 login is now supported." in md
 
    def test_sha_links(self, formatter, entry):
        md = formatter.render(entry)
        # SHA link should point to commit
        assert "https://github.com/example/myrepo/commit/" in md
 
    def test_emoji_in_headers(self, formatter, entry):
        md = formatter.render(entry)
        assert "💥" in md  # breaking
        assert "✨" in md  # feat
        assert "🐛" in md  # fix
 
    def test_no_emoji_when_disabled(self, entry):
        fmt = MarkdownFormatter(use_emoji=False)
        md = fmt.render(entry)
        assert "💥" not in md
        assert "✨" not in md
 
    def test_empty_groups_skipped(self, formatter):
        entry = ChangelogEntry(
            version="v1.0.0",
            date=datetime(2024, 1, 1, tzinfo=timezone.utc),
            groups=[CommitGroup(commit_type=CommitType.FEAT, commits=[])],
        )
        md = formatter.render(entry)
        assert "New Features" not in md
 
    def test_full_file_has_header(self, formatter, entry):
        md = formatter.render_full_file([entry])
        assert md.startswith("# Changelog")
        assert "Keep a Changelog" in md
