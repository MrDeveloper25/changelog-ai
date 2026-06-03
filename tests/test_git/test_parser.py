"""Unit tests for CommitParser."""
 
import pytest
from datetime import datetime, timezone
 
from changelog_ai.git.parser import CommitParser
from changelog_ai.models import Author, Commit, CommitType
 
 
def _raw(message: str) -> Commit:
    return Commit(
        sha="a" * 40,
        short_sha="aaaaaaa",
        message=message,
        author=Author("Test User", "test@example.com"),
        timestamp=datetime(2024, 1, 1, tzinfo=timezone.utc),
        subject=message.split("\n")[0],
    )
 
 
@pytest.fixture
def parser():
    return CommitParser()
 
 
class TestConventionalCommits:
    def test_feat(self, parser):
        c = _raw("feat: add dark mode")
        parser._parse(c)
        assert c.commit_type == CommitType.FEAT
        assert c.subject == "add dark mode"
        assert c.scope is None
 
    def test_fix_with_scope(self, parser):
        c = _raw("fix(auth): handle expired tokens")
        parser._parse(c)
        assert c.commit_type == CommitType.FIX
        assert c.scope == "auth"
        assert c.subject == "handle expired tokens"
 
    def test_breaking_exclamation(self, parser):
        c = _raw("feat!: remove v1 API")
        parser._parse(c)
        assert c.is_breaking is True
        assert c.commit_type == CommitType.BREAKING
 
    def test_breaking_footer(self, parser):
        c = _raw("feat: new auth\n\nBREAKING CHANGE: removes Basic auth")
        parser._parse(c)
        assert c.is_breaking is True
 
    def test_docs(self, parser):
        c = _raw("docs(api): add OpenAPI spec")
        parser._parse(c)
        assert c.commit_type == CommitType.DOCS
 
    def test_chore(self, parser):
        c = _raw("chore: update CI config")
        parser._parse(c)
        assert c.commit_type == CommitType.CHORE
 
    def test_perf(self, parser):
        c = _raw("perf(db): batch insert optimisation")
        parser._parse(c)
        assert c.commit_type == CommitType.PERF
 
 
class TestInferredTypes:
    def test_infer_feat_from_add(self, parser):
        c = _raw("Add new export button")
        parser._parse(c)
        assert c.commit_type == CommitType.FEAT
 
    def test_infer_fix_from_fix(self, parser):
        c = _raw("Fix crash on logout")
        parser._parse(c)
        assert c.commit_type == CommitType.FIX
 
    def test_infer_docs(self, parser):
        c = _raw("Update README with badges")
        parser._parse(c)
        assert c.commit_type == CommitType.DOCS
 
    def test_unknown_falls_back(self, parser):
        c = _raw("Miscellaneous housekeeping xyz")
        parser._parse(c)
        assert c.commit_type in (CommitType.CHORE, CommitType.UNKNOWN)
 
    def test_parse_all(self, parser):
        commits = [_raw("feat: a"), _raw("fix: b"), _raw("docs: c")]
        result = parser.parse_all(commits)
        assert len(result) == 3
        assert result[0].commit_type == CommitType.FEAT
        assert result[1].commit_type == CommitType.FIX
        assert result[2].commit_type == CommitType.DOCS