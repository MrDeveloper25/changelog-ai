"""Main pipeline: orchestrate the 4 phases of changelog generation.
 
Phase 1 — Read:    GitReader + CommitParser
Phase 2 — Group:   CommitScorer + CommitClassifier + CommitMerger
Phase 3 — Draft:   LLMAdapter + prompts + LLMCache
Phase 4 — Render:  MarkdownFormatter / JsonFormatter / HtmlFormatter
"""
 
from __future__ import annotations
 
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from changelog_ai.config import load_or_create_default_config
from changelog_ai.llm.base import execute_llm_with_recovery
from changelog_ai.config import Config
from changelog_ai.formatter.html import HtmlFormatter
from changelog_ai.formatter.json_fmt import JsonFormatter
from changelog_ai.formatter.markdown import MarkdownFormatter
from changelog_ai.git.parser import CommitParser
from changelog_ai.git.reader import GitReader
from changelog_ai.grouper.classifier import CommitClassifier
from changelog_ai.grouper.merger import CommitMerger
from changelog_ai.grouper.scorer import CommitScorer
from changelog_ai.llm import LLMCache, LLMConfig, get_adapter
from changelog_ai.llm.prompt import build_entry_intro_prompt, build_group_prompt
from changelog_ai.models import ChangelogEntry
 
logger = logging.getLogger(__name__)
 


def detect_git_repo(start_path: str = ".") -> Repo:
    """Search the Git repository recursively up."""
    try:
        return Repo(start_path, search_parent_directories=True)
    except (InvalidGitRepositoryError, NoSuchPathError):
        print("❌ Error: The current directory or its superiors do not contain a valid Git repository (.git).")
        raise SystemExit(1)
def run_pipeline(target_path: str, dry_run: bool = False):
    """Block execution of the complete process (Zero-Config)."""
    # 1. Entorno e infraestructura 
    repo = detect_git_repo(target_path)
    config = load_or_create_default_config()

 
    commits = []

    # 3. Procesamiento y robustez de IA

    raw_output = execute_llm_with_recovery(commits, config, prompt_render_func=None)


    #4. Formateador y Escritura/Publisher
    if dry_run:
        print("\n-- [DRY RUN PREVIEW] ---")
        print(raw_output)
    else:
        output_file = config["changelog"]["output"]
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(raw_output)
        print(f" Changelog generado eficientemente en: {output_file}")
 
class Pipeline:
    """End-to-end changelog generation pipeline."""
 
    def __init__(self, config: Config, repo_path: str | Path = ".") -> None:
        self.config = config
        self.repo_path = Path(repo_path)
 
    def run(
        self,
        version: Optional[str] = None,
        since: Optional[str] = None,
        dry_run: bool = False,
    ) -> ChangelogEntry:
        """Run all phases and return (and optionally publish) a ChangelogEntry."""
        cfg = self.config
 
        # ── Phase 1: Read ──────────────────────────────────────────────
        logger.info("Phase 1: Reading repository…")
        reader = GitReader(self.repo_path)
        parser = CommitParser()
 
        since_ref = since or cfg.changelog.since
        commits = reader.get_commits(since=since_ref)
        parser.parse_all(commits)
 
        repo_url = cfg.changelog.repo_url or reader.get_remote_url()
        latest_tag = reader.get_latest_tag()
        resolved_version = version or (latest_tag.name if latest_tag else "Unreleased")
        entry_date = latest_tag.timestamp if latest_tag else datetime.now(tz=timezone.utc)
 
        logger.info("Found %d commits since %s", len(commits), since_ref or "beginning")
 
        # ── Phase 2: Group ─────────────────────────────────────────────
        logger.info("Phase 2: Scoring and classifying commits…")
        scorer = CommitScorer()
        classifier = CommitClassifier(
            skip_patterns=cfg.grouper.skip_patterns or None,
            min_score=cfg.grouper.min_score,
        )
        merger = CommitMerger(
            merge_related=cfg.grouper.merge_related,
            merge_threshold=cfg.grouper.merge_threshold,
        )
 
        scorer.score_all(commits)
        filtered = classifier.filter(commits)
        groups = merger.group(filtered)
 
        logger.info(
            "%d commits → %d included → %d groups",
            len(commits), len(filtered), len(groups),
        )
 
        entry = ChangelogEntry(
            version=resolved_version,
            date=entry_date,
            groups=groups,
            repo_url=repo_url,
            all_commits=commits,
        )
 
        # ── Phase 3: Draft with LLM ────────────────────────────────────
        logger.info("Phase 3: Drafting with LLM…")
        llm_cfg = LLMConfig(
            provider=cfg.llm.provider,
            model=cfg.llm.model,
            api_key=cfg.llm.api_key,
            temperature=cfg.llm.temperature,
            max_tokens=cfg.llm.max_tokens,
            base_url=cfg.llm.base_url,
        )
        adapter = get_adapter(llm_cfg)
        cache = LLMCache(cfg.llm.cache_dir) if cfg.llm.cache else None
 
        for group in entry.groups:
            prompt = build_group_prompt(group, resolved_version)
            cached = cache.get(prompt, llm_cfg.model) if cache else None
            if cached:
                group.ai_summary = cached
            else:
                summary = adapter.summarize_commits(prompt)
                group.ai_summary = summary
                if cache:
                    cache.set(prompt, llm_cfg.model, summary)
 
        # Entry-level intro
        intro_prompt = build_entry_intro_prompt(entry)
        cached_intro = cache.get(intro_prompt, llm_cfg.model) if cache else None
        if cached_intro:
            entry.intro = cached_intro
        else:
            entry.intro = adapter.summarize_commits(intro_prompt)
            if cache:
                cache.set(intro_prompt, llm_cfg.model, entry.intro)
 
        # ── Phase 4: Render ────────────────────────────────────────────
        logger.info("Phase 4: Rendering…")
        fmt = cfg.changelog.format.lower()
        fmt_cfg = cfg.formatter
 
        if fmt == "markdown":
            formatter = MarkdownFormatter(
                show_sha=fmt_cfg.show_sha,
                sha_length=fmt_cfg.sha_length,
                show_authors=fmt_cfg.show_authors,
                use_emoji=fmt_cfg.use_emoji,
                repo_url=repo_url,
            )
            content = formatter.render(entry)
        elif fmt == "json":
            content = JsonFormatter().render(entry)
        elif fmt == "html":
            content = HtmlFormatter().render(entry)
        else:
            raise ValueError(f"Unknown format: {fmt}")
 
        # ── Publish ────────────────────────────────────────────────────
        if not dry_run:
            self._publish(content, entry, resolved_version)
 
        logger.info("Pipeline complete.")
        entry._rendered_content = content  # type: ignore[attr-defined]
        return entry
 
    def _publish(self, content: str, entry: ChangelogEntry, version: str) -> None:
        pub_cfg = self.config.publishers
 
        if pub_cfg.file_enabled:
            from changelog_ai.publishers.file import FilePublisher
            fp = FilePublisher(pub_cfg.file_path, pub_cfg.file_mode)
            path = fp.publish(content)
            logger.info("Wrote changelog to %s", path)
 
        if pub_cfg.github_enabled:
            from changelog_ai.publishers.github import GitHubPublisher
            import os
            repo = os.environ.get("GITHUB_REPOSITORY", "")
            if repo:
                gp = GitHubPublisher(repo, draft=pub_cfg.github_draft,
                                     prerelease=pub_cfg.github_prerelease)
                url = gp.publish(version, content)
                logger.info("GitHub Release: %s", url)
 
        if pub_cfg.slack_enabled:
            from changelog_ai.publishers.slack import SlackPublisher
            sp = SlackPublisher(channel=pub_cfg.slack_channel)
            sp.publish(version, entry.intro or "", None)