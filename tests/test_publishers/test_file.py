"""Unit tests for FilePublisher."""

from changelog_ai.publishers.file import FilePublisher


def test_creates_file(tmp_path):
    path = FilePublisher(tmp_path / "CHANGELOG.md").publish("## v1\n")
    assert path.read_text(encoding="utf-8") == "## v1\n"


def test_prepend_keeps_existing(tmp_path):
    target = tmp_path / "CHANGELOG.md"
    target.write_text("## v1\n", encoding="utf-8")
    FilePublisher(target, "prepend").publish("## v2\n")
    assert target.read_text(encoding="utf-8") == "## v2\n\n## v1\n"


def test_append(tmp_path):
    target = tmp_path / "CHANGELOG.md"
    target.write_text("## v1", encoding="utf-8")
    FilePublisher(target, "append").publish("## v2")
    assert target.read_text(encoding="utf-8") == "## v1\n## v2"


def test_overwrite(tmp_path):
    target = tmp_path / "CHANGELOG.md"
    target.write_text("old", encoding="utf-8")
    FilePublisher(target, "overwrite").publish("new")
    assert target.read_text(encoding="utf-8") == "new"
