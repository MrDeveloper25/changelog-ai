"""Load and validate changelog-ai configuration."""
 
from __future__ import annotations
 
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional
 
if sys.version_info >= (3, 11):
    import tomllib
else:
    try:
        import tomllib
    except ImportError:
        import tomli as tomllib  # type: ignore[no-reuse-import]
 
 
DEFAULT_CONFIG_FILES = {
    "changelog": {
        "output":"CHANGELOG.md",
        "format":"markdown",
        "spec": "keep-a-changelog"
    },
    "llm": {
        "provider": "anthropic",
        "model": "claude-haiku-4-5",
        "temperature": 0.3,
        "max-tokens": 2048,
        "cache": True,
        "cache_dir": ".changelog-ai-cache"    
    },
    "grouper": {
        "min_score": 0.2,
        "skip_patterns": [
            r"^chore\(deps\):",
            r"^chore\(release\):",
            r"^Merge (pull request|branch)",
            r"^\[skip changelog\]",
            r"^wip:"
        ],
        "merge_related": True,
        "merge_threshold": 0.8
    },
    "formatter": {
        "show_sha": True,
        "use_emoji": False,
        "show_authors": True,
        "sha_lenghth": 7,
        "group_by": "type",
        "date_format": "%Y-%m-%d"

    },
    "publishers": {
        "file": {
            "enabled": True,
            "path": "CHANGELOG.md",
            "mode": "prepend"
        }
    }
    #{"changelog.config.toml", ".changelog-ai.toml"}
}


def load_or_create_default_config(config_name: str = "changelog.config.toml") -> dict:
    """Carga de configuracion transparente. Si no existe, retorna los defaults."""
    config_path = Path(config_name) 
    if not config_path.exists():
        return DEFAULT_CONFIG_FILES
    
    try:
        with open(config_path, "rb") as f:
            user_config = tomllib.load(f)

        #Mezcla recursiva basica para no perder los defaults no especificados por el usuario
        merged = DEFAULT_CONFIG_FILES.copy()
        for key, value in user_config.items():
            if isinstance(value, dict) and key in merged:
                merged[key] = {**merged[key], **value}
            else:
                merged[key] = value
            return merged
    except Exception:
        # Ante cualquier error de parseo del TOML, salvemos la ejecucion usando defaults
        return DEFAULT_CONFIG_FILES
    
    
 
 
@dataclass
class ChangelogConfig:
    output: str = "CHANGELOG.md"
    format: str = "markdown"
    repo_url: Optional[str] = None
    since: Optional[str] = None
 
 
@dataclass
class LLMConfig:
    provider: str = "anthropic"
    model: str = "claude-haiku-4-5"
    api_key: Optional[str] = None
    temperature: float = 0.3
    max_tokens: int = 2048
    cache: bool = True
    cache_dir: str = ".changelog-ai-cache"
    base_url: Optional[str] = None  # Ollama
 
 
@dataclass
class GrouperConfig:
    min_score: float = 0.2
    skip_patterns: list[str] = field(default_factory=list)
    merge_related: bool = True
    merge_threshold: float = 0.8
 
 
@dataclass
class FormatterConfig:
    show_sha: bool = True
    sha_length: int = 7
    show_authors: bool = False
    group_by: str = "type"
    date_format: str = "%Y-%m-%d"
    use_emoji: bool = True
 
 
@dataclass
class PublishersConfig:
    file_enabled: bool = True
    file_path: str = "CHANGELOG.md"
    file_mode: str = "prepend"
 
    github_enabled: bool = False
    github_draft: bool = False
    github_prerelease: bool = False
 
    slack_enabled: bool = False
    slack_channel: str = "#releases"
 
 
@dataclass
class Config:
    changelog: ChangelogConfig = field(default_factory=ChangelogConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    grouper: GrouperConfig = field(default_factory=GrouperConfig)
    formatter: FormatterConfig = field(default_factory=FormatterConfig)
    publishers: PublishersConfig = field(default_factory=PublishersConfig)
 
    @classmethod
    def load(cls, path: Optional[str | Path] = None) -> "Config":
        """Load config from a TOML file, falling back to defaults."""
        config_path = _find_config(path)
        if config_path is None:
            return cls()
 
        with open(config_path, "rb") as f:
            raw: dict[str, Any] = tomllib.load(f)
 
        return cls(
            changelog=_parse_changelog(raw.get("changelog", {})),
            llm=_parse_llm(raw.get("llm", {})),
            grouper=_parse_grouper(raw.get("grouper", {})),
            formatter=_parse_formatter(raw.get("formatter", {})),
            publishers=_parse_publishers(raw.get("publishers", {})),
        )
 
 
def _find_config(path: Optional[str | Path]) -> Optional[Path]:
    if path:
        p = Path(path)
        return p if p.exists() else None
    for name in DEFAULT_CONFIG_FILES:
        p = Path(name)
        if p.exists():
            return p
    return None
 
 
def _parse_changelog(d: dict) -> ChangelogConfig:
    return ChangelogConfig(
        output=d.get("output", "CHANGELOG.md"),
        format=d.get("format", "markdown"),
        repo_url=d.get("repo_url"),
        since=d.get("since"),
    )
 
 
def _parse_llm(d: dict) -> LLMConfig:
    ollama_section = d.get("ollama", {})
    return LLMConfig(
        provider=d.get("provider", "anthropic"),
        model=d.get("model", "claude-haiku-4-5"),
        api_key=d.get("api_key"),
        temperature=d.get("temperature", 0.3),
        max_tokens=d.get("max_tokens", 2048),
        cache=d.get("cache", True),
        cache_dir=d.get("cache_dir", ".changelog-ai-cache"),
        base_url=ollama_section.get("base_url"),
    )
 
 
def _parse_grouper(d: dict) -> GrouperConfig:
    return GrouperConfig(
        min_score=d.get("min_score", 0.2),
        skip_patterns=d.get("skip_patterns", []),
        merge_related=d.get("merge_related", True),
        merge_threshold=d.get("merge_threshold", 0.8),
    )
 
 
def _parse_formatter(d: dict) -> FormatterConfig:
    return FormatterConfig(
        show_sha=d.get("show_sha", True),
        sha_length=d.get("sha_length", 7),
        show_authors=d.get("show_authors", False),
        group_by=d.get("group_by", "type"),
        date_format=d.get("date_format", "%Y-%m-%d"),
        use_emoji=d.get("use_emoji", True),
    )
 
 
def _parse_publishers(d: dict) -> PublishersConfig:
    file_cfg = d.get("file", {})
    gh_cfg = d.get("github", {})
    slack_cfg = d.get("slack", {})
    return PublishersConfig(
        file_enabled=file_cfg.get("enabled", True),
        file_path=file_cfg.get("path", "CHANGELOG.md"),
        file_mode=file_cfg.get("mode", "prepend"),
        github_enabled=gh_cfg.get("enabled", False),
        github_draft=gh_cfg.get("draft", False),
        github_prerelease=gh_cfg.get("prerelease", False),
        slack_enabled=slack_cfg.get("enabled", False),
        slack_channel=slack_cfg.get("channel", "#releases"),
    )