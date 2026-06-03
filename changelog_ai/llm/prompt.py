"""Build the prompts sent to the LLM for changelog generation."""
 
from __future__ import annotations
 
from changelog_ai.models import ChangelogEntry, Commit, CommitGroup
 
 
def build_group_prompt(group: CommitGroup, version: str) -> str:
    """Prompt asking the LLM to summarize a single commit group."""
    commit_lines = []
    for c in group.commits[:30]:  # cap to avoid token overflow
        scope_prefix = f"({c.scope}) " if c.scope else ""
        body_hint = f"\n   Details: {c.body[:200]}" if c.body else ""
        commit_lines.append(f"- {scope_prefix}{c.subject}{body_hint}")
 
    commits_block = "\n".join(commit_lines)
 
    return f"""You are writing the "{group.heading}" section of a software changelog for version {version}.
 
Here are the raw commits in this section:
{commits_block}
 
Write a concise summary (2-4 sentences) that:
- Describes what changed from a USER perspective
- Groups related changes together
- Highlights the most important improvements
- Avoids technical implementation details unless they matter to users
 
Return ONLY the summary text, no headings or bullet points."""
 
 
def build_entry_intro_prompt(entry: ChangelogEntry) -> str:
    """Prompt for a brief intro paragraph for the whole release."""
    type_counts: dict[str, int] = {}
    for group in entry.groups:
        type_counts[group.heading] = len(group.commits)
 
    summary_lines = [f"  - {count} {heading}" for heading, count in type_counts.items()]
    summary_block = "\n".join(summary_lines)
 
    return f"""Write a ONE sentence introduction for the {entry.version} release of a software project.
 
This release contains:
{summary_block}
 
The intro should be exciting but professional. Mention the most important change type.
Return ONLY the single sentence, no quotes."""
 
 
def build_commit_summary_prompt(commit: Commit) -> str:
    """Prompt for summarizing a single complex commit."""
    diff_hint = ""
    if commit.diff and commit.diff.files:
        paths = ", ".join(f.path for f in commit.diff.files[:5])
        diff_hint = f"\nFiles changed: {paths}"
 
    return f"""Rewrite the following git commit message as a clear, user-facing changelog entry (one sentence, max 100 chars):
 
Commit: {commit.subject}
{f"Body: {commit.body[:300]}" if commit.body else ""}
{diff_hint}
 
Return ONLY the rewritten sentence."""