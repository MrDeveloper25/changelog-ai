"""Unit tests for CommitClassifier and CommitMerger."""

import pytest

from changelog_ai.grouper.classifier import CommitClassifier
from changelog_ai.grouper.merger import CommitMerger
from changelog_ai.models import CommitType
from tests.fixtures.mock_commits import (
    BREAKING_COMMIT,
    CHORE_COMMIT,
    DOCS_COMMIT,
    FEAT_COMMIT,
    FIX_COMMIT,
    SKIP_COMMIT,
    make_commit,
)


@pytest.fixture
def classifier():
    return CommitClassifier()


class TestClassifier:
    def test_includes_feature(self, classifier):
        assert classifier.should_include(FEAT_COMMIT)

    def test_includes_fix(self, classifier):
        assert classifier.should_include(FIX_COMMIT)

    def test_skips_dependency_bump(self, classifier):
        assert not classifier.should_include(CHORE_COMMIT)

    def test_skips_skip_changelog_marker(self, classifier):
        assert not classifier.should_include(SKIP_COMMIT)

    def test_skips_merge_commits(self, classifier):
        merge = make_commit("m1", "Merge pull request #12 from x/y", CommitType.UNKNOWN, 0.9)
        assert not classifier.should_include(merge)

    def test_skips_below_min_score(self):
        low = make_commit("l1", "feat: tiny tweak", CommitType.FEAT, 0.1)
        assert not CommitClassifier(min_score=0.2).should_include(low)

    def test_low_signal_type_needs_high_score(self, classifier):
        small = make_commit("c1", "chore: tidy config", CommitType.CHORE, 0.4)
        big = make_commit("c2", "chore: rewrite build", CommitType.CHORE, 0.8)
        assert not classifier.should_include(small)
        assert classifier.should_include(big)

    def test_include_low_signal_flag(self):
        small = make_commit("c1", "chore: tidy config", CommitType.CHORE, 0.4)
        assert CommitClassifier(include_low_signal=True).should_include(small)

    def test_custom_skip_patterns(self):
        clf = CommitClassifier(skip_patterns=[r"^feat\(auth\)"])
        assert not clf.should_include(FEAT_COMMIT)
        assert clf.should_include(FIX_COMMIT)

    def test_filter(self, classifier):
        kept = classifier.filter([FEAT_COMMIT, CHORE_COMMIT, FIX_COMMIT, SKIP_COMMIT])
        assert kept == [FEAT_COMMIT, FIX_COMMIT]


class TestMerger:
    def test_breaking_first_then_feat_then_fix(self):
        groups = CommitMerger().group([FIX_COMMIT, FEAT_COMMIT, BREAKING_COMMIT, DOCS_COMMIT])
        assert [g.commit_type for g in groups] == [
            CommitType.BREAKING,
            CommitType.FEAT,
            CommitType.FIX,
            CommitType.DOCS,
        ]

    def test_sorted_by_score_within_group(self):
        low = make_commit("f1", "feat: a", CommitType.FEAT, 0.3)
        high = make_commit("f2", "feat: b", CommitType.FEAT, 0.9)
        (group,) = CommitMerger().group([low, high])
        assert group.commits == [high, low]

    def test_missing_type_goes_to_unknown(self):
        c = make_commit("u1", "something", CommitType.FEAT, 0.5)
        c.commit_type = None
        (group,) = CommitMerger().group([c])
        assert group.commit_type == CommitType.UNKNOWN

    def test_empty(self):
        assert CommitMerger().group([]) == []
