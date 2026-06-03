"""End-to-end pipeline test using a mock LLM adapter."""
 
from __future__ import annotations
 
import pytest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch
 
from changelog_ai.config import Config
from changelog_ai.models import ChangelogEntry
 
 
class MockLLMAdapter:
    """LLM adapter that returns deterministic responses for testing."""
 
    def __init__(self, *args, **kwargs):
        pass
 
    def summarize_commits(self, prompt: str) -> str:
        if "intro" in prompt.lower() or "introduction" in prompt.lower():
            return "This release brings important improvements and bug fixes."
        return "Several improvements were made in this area."
 
    def complete(self, prompt: str, system=None) -> str:
        return self.summarize_commits(prompt)
 
 
@pytest.fixture
def mock_commits():
    from tests.fixtures.mock_commits import (
        FEAT_COMMIT, FIX_COMMIT, BREAKING_COMMIT, PERF_COMMIT
    )
    return [FEAT_COMMIT, FIX_COMMIT, BREAKING_COMMIT, PERF_COMMIT]
 
 
@pytest.fixture
def default_config(tmp_path):
    cfg = Config()
    cfg.publishers.file_enabled = False  # Don't write files in tests
    cfg.publishers.github_enabled = False
    cfg.publishers.slack_enabled = False
    cfg.llm.cache = False
    return cfg
 
 
class TestPipelineE2E:
    def test_pipeline_returns_entry(self, mock_commits, default_config, tmp_path):
        """Full pipeline should return a valid ChangelogEntry."""
        from changelog_ai.pipeline import Pipeline
 
        with (
            patch("changelog_ai.pipeline.GitReader") as MockReader,
            patch("changelog_ai.pipeline.get_adapter", return_value=MockLLMAdapter()),
        ):
            # Set up mock reader
            reader_instance = MockReader.return_value
            reader_instance.get_commits.return_value = mock_commits
            reader_instance.get_latest_tag.return_value = MagicMock(
                name="v1.0.0",
                timestamp=datetime(2024, 6, 1, tzinfo=timezone.utc),
            )
            reader_instance.get_remote_url.return_value = "https://github.com/example/repo"
 
            pipeline = Pipeline(default_config, repo_path=tmp_path)
            entry = pipeline.run(dry_run=True)
 
        assert isinstance(entry, ChangelogEntry)
        assert entry.version is not None
        assert len(entry.groups) > 0
 
    def test_pipeline_groups_breaking_first(self, mock_commits, default_config, tmp_path):
        """Breaking changes should appear as the first group."""
        from changelog_ai.pipeline import Pipeline
        from changelog_ai.models import CommitType
 
        with (
            patch("changelog_ai.pipeline.GitReader") as MockReader,
            patch("changelog_ai.pipeline.get_adapter", return_value=MockLLMAdapter()),
        ):
            reader_instance = MockReader.return_value
            reader_instance.get_commits.return_value = mock_commits
            reader_instance.get_latest_tag.return_value = MagicMock(
                name="v2.0.0",
                timestamp=datetime(2024, 6, 1, tzinfo=timezone.utc),
            )
            reader_instance.get_remote_url.return_value = None
 
            pipeline = Pipeline(default_config, repo_path=tmp_path)
            entry = pipeline.run(dry_run=True)
 
        first_group = entry.groups[0]
        assert first_group.commit_type == CommitType.BREAKING
 
    def test_pipeline_sets_ai_summaries(self, mock_commits, default_config, tmp_path):
        """Each group should have an AI-generated summary."""
        from changelog_ai.pipeline import Pipeline
 
        with (
            patch("changelog_ai.pipeline.GitReader") as MockReader,
            patch("changelog_ai.pipeline.get_adapter", return_value=MockLLMAdapter()),
        ):
            reader_instance = MockReader.return_value
            reader_instance.get_commits.return_value = mock_commits
            reader_instance.get_latest_tag.return_value = MagicMock(
                name="v1.0.0",
                timestamp=datetime(2024, 6, 1, tzinfo=timezone.utc),
            )
            reader_instance.get_remote_url.return_value = None
 
            pipeline = Pipeline(default_config, repo_path=tmp_path)
            entry = pipeline.run(dry_run=True)
 
        for group in entry.groups:
            assert group.ai_summary is not None
            assert len(group.ai_summary) > 0
 
    def test_rendered_content_is_markdown(self, mock_commits, default_config, tmp_path):
        """_rendered_content should be valid Markdown."""
        from changelog_ai.pipeline import Pipeline
 
        with (
            patch("changelog_ai.pipeline.GitReader") as MockReader,
            patch("changelog_ai.pipeline.get_adapter", return_value=MockLLMAdapter()),
        ):
            reader_instance = MockReader.return_value
            reader_instance.get_commits.return_value = mock_commits
            reader_instance.get_latest_tag.return_value = MagicMock(
                name="v1.0.0",
                timestamp=datetime(2024, 6, 1, tzinfo=timezone.utc),
            )
            reader_instance.get_remote_url.return_value = None
 
            pipeline = Pipeline(default_config, repo_path=tmp_path)
            entry = pipeline.run(dry_run=True)
 
        content = getattr(entry, "_rendered_content", "")
        assert "##" in content          # has version header
        assert "###" in content         # has section headers
        assert entry.version in content