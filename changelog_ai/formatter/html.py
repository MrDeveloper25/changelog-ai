"""Render a ChangelogEntry as HTML for dashboards and web views."""
 
from __future__ import annotations
 
from changelog_ai.models import ChangelogEntry
 
 
_HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Changelog {version}</title>
  <style>
    :root {{
      --bg: #0f1117; --surface: #1a1d27; --border: #2a2d3a;
      --text: #e2e8f0; --muted: #8892a4; --accent: #6366f1;
      --green: #22c55e; --red: #ef4444; --yellow: #f59e0b;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ background: var(--bg); color: var(--text); font-family: system-ui, sans-serif;
            padding: 2rem; max-width: 800px; margin: 0 auto; line-height: 1.6; }}
    h1 {{ font-size: 1.8rem; margin-bottom: 0.25rem; color: #fff; }}
    .date {{ color: var(--muted); font-size: 0.9rem; margin-bottom: 1.5rem; }}
    .intro {{ background: var(--surface); border-left: 3px solid var(--accent);
              padding: 0.75rem 1rem; border-radius: 4px; margin-bottom: 1.5rem;
              color: var(--muted); font-style: italic; }}
    .section {{ margin-bottom: 2rem; }}
    .section-title {{ font-size: 1.1rem; font-weight: 600; margin-bottom: 0.75rem;
                       padding-bottom: 0.4rem; border-bottom: 1px solid var(--border); }}
    .ai-summary {{ color: var(--muted); font-size: 0.88rem; margin-bottom: 0.75rem;
                   font-style: italic; }}
    .commit {{ display: flex; gap: 0.75rem; padding: 0.4rem 0;
               border-bottom: 1px solid var(--border); align-items: flex-start; }}
    .commit:last-child {{ border-bottom: none; }}
    .sha {{ font-family: monospace; font-size: 0.78rem; color: var(--accent);
            background: var(--surface); padding: 0.1rem 0.4rem; border-radius: 3px;
            white-space: nowrap; text-decoration: none; }}
    .sha:hover {{ text-decoration: underline; }}
    .scope {{ font-weight: 600; color: var(--yellow); }}
    .author {{ color: var(--muted); font-size: 0.8rem; margin-top: 0.1rem; }}
  </style>
</head>
<body>
  <h1>🚀 {version}</h1>
  <div class="date">{date}</div>
  {intro_html}
  {sections_html}
</body>
</html>"""
 
 
class HtmlFormatter:
    """Produce a self-contained HTML changelog page."""
 
    def render(self, entry: ChangelogEntry) -> str:
        intro_html = (
            f'<div class="intro">{entry.intro}</div>' if entry.intro else ""
        )
        sections_html = "\n".join(
            self._render_section(group, entry.repo_url) for group in entry.groups
        )
        return _HTML_TEMPLATE.format(
            version=entry.version,
            date=entry.date.strftime("%B %d, %Y"),
            intro_html=intro_html,
            sections_html=sections_html,
        )
 
    def _render_section(self, group, repo_url) -> str:
        ai_summary_html = (
            f'<div class="ai-summary">{group.ai_summary}</div>'
            if group.ai_summary
            else ""
        )
        commits_html = "\n".join(
            self._render_commit(c, repo_url) for c in group.commits
        )
        return (
            f'<div class="section">'
            f'<div class="section-title">{group.emoji} {group.heading}</div>'
            f"{ai_summary_html}"
            f"{commits_html}"
            f"</div>"
        )
 
    def _render_commit(self, commit, repo_url) -> str:
        sha = commit.sha[:7]
        sha_html = (
            f'<a class="sha" href="{repo_url}/commit/{commit.sha}">{sha}</a>'
            if repo_url
            else f'<span class="sha">{sha}</span>'
        )
        scope_html = (
            f'<span class="scope">{commit.scope}:</span> ' if commit.scope else ""
        )
        subject = commit.ai_summary or commit.subject or commit.message[:80]
        return (
            f'<div class="commit">'
            f"{sha_html}"
            f"<div><div>{scope_html}{subject}</div></div>"
            f"</div>"
        )