
"""changelog-ai CLI — generate beautiful changelogs from git commits."""
 
from __future__ import annotations
 
import logging
from pathlib import Path
from typing import Optional
from changelog_ai.pipeline import run_pipeline

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.syntax import Syntax
from rich.table import Table
 


app = typer.Typer(
    name="changelog-ai",
    help="Generate human-readable CHANGELOGs from git commits using AI.",
    add_completion=True,
    rich_markup_mode="rich",
)

console = Console()
err_console = Console(stderr=True)
 
 
def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.WARNING
    logging.basicConfig(level=level, format="%(levelname)s  %(name)s  %(message)s")
 
 
# ──────────────────────────────────────────────────────────────────────────────
# (Zero-Config: changelog-ai .)
# ──────────────────────────────────────────────────────────────────────────────
 

@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    path: str = typer.Argument(".", help="Execution path to the Git repository."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Print the result without modify files."),
    verbose: bool = typer.Option(False, "--verbose", help="Show debug logs."),
):
    """Default unified input flow for commands of type: changelog-ai ."""
    if ctx.invoked_subcommand is not None:
        return
    
    _setup_logging(verbose)

    from changelog_ai.config import Config
    from changelog_ai.pipeline import Pipeline



    try:
        cfg = Config.load()
    except Exception:

        from changelog_ai.config import DEFAULT_CONFIG_FILES
        cfg = DEFAULT_CONFIG_FILES



    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task("Generating changelog automatically...", total=None)
        try:
            pipeline = Pipeline(cfg, repo_path=Path(path))
            entry = pipeline.run(dry_run=dry_run)
        except Exception as exc:
            err_console.print(f"[bold red]Error:[/] {exc}")
            raise typer.Exit(1)
        
        content = getattr(entry, "_rendered_content", "")
    

    if dry_run:
        console.print(Panel("[bold yellow]DRY RUN[/] - output not written"))
        if getattr(cfg.changelog, "format", "markdown") == "markdown":
            console.print(Syntax(content, "markdown", theme="monokai"))
        else:
            console.print(content)
    else:
        if entry:
            console.print(
                Panel(
                    f"[bold green]✓[/] Changelog generated for [bold]{entry.version}[/]\n"
                    f"{len(entry.all_commits)} commits → {len(entry.groups)} sections",
                    title="changelog-ai",
                    border_style="green",  
                )
            )

   
# ──────────────────────────────────────────────────────────────────────────────
# (RUN)
# ──────────────────────────────────────────────────────────────────────────────



@app.command()
def run(
    emoji: bool | None = typer.Option(
        None, 
        "--emoji/--no-emoji",
        help="Enable or disable emoji section headers",
    ),
    version: Optional[str] = typer.Option(
        None, "--version", "-v", help="Version string (e.g. v1.2.0). Auto-detected from tags."
    ),
    since: Optional[str] = typer.Option(
        None, "--since", "-s", help="Start from a tag, SHA, or date (e.g. v1.1.0 or 2024-01-01)."
    ),
    config: Optional[Path] = typer.Option(
        None, "--config", "-c", help="Path to changelog.config.toml."
    ),
    repo: Path = typer.Option(
        Path("."), "--repo", "-r", help="Path to the git repository."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Generate but do not write or publish."
    ),
    format: Optional[str] = typer.Option(
        None, "--format", "-f", help="Output format: markdown | json | html."
    ),
    verbose: bool = typer.Option(False, "--verbose", help="Show debug logs."),
) -> None:
    """[bold green]Generate[/] a changelog from recent git commits."""
    _setup_logging(verbose)
 
    from changelog_ai.config import Config
    from changelog_ai.pipeline import Pipeline
 
    cfg = Config.load(config)

    if emoji is not None:
        cfg.formatter.use_emoji = emoji
    if format:
        cfg.changelog.format = format
 
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task("Generating changelog…", total=None)
        try:
            pipeline = Pipeline(cfg, repo_path=repo)
            entry = pipeline.run(version=version, since=since, dry_run=dry_run)
        except Exception as exc:
            err_console.print(f"[bold red]Error:[/] {exc}")
            raise typer.Exit(1)
 
        content = getattr(entry, "_rendered_content", "")
 
    if dry_run:
        console.print(Panel("[bold yellow]DRY RUN[/] — output not written"))
        if cfg.changelog.format == "markdown":
            console.print(Syntax(content, "markdown", theme="monokai"))
        else:
            console.print(content)
    else:
        console.print(
            Panel(
                f"[bold green]✓[/] Changelog generated for [bold]{entry.version}[/]\n"
                f"{len(entry.all_commits)} commits → {len(entry.groups)} sections",
                title="changelog-ai",
                border_style="green",
            )
        )
 
 
# ──────────────────────────────────────────────────────────────────────────────
# preview
# ──────────────────────────────────────────────────────────────────────────────
 
@app.command()
def preview(
    since: Optional[str] = typer.Option(None, "--since", "-s"),
    config: Optional[Path] = typer.Option(None, "--config", "-c"),
    repo: Path = typer.Option(Path("."), "--repo", "-r"),
    verbose: bool = typer.Option(False, "--verbose"),
) -> None:
    """[bold blue]Preview[/] the changelog without writing anything (dry-run shortcut)."""
    ctx = typer.get_current_context()
    ctx.invoke(run, since=since, config=config, repo=repo, dry_run=True, verbose=verbose)
 
 
# ──────────────────────────────────────────────────────────────────────────────
# init
# ──────────────────────────────────────────────────────────────────────────────
 
@app.command()
def init(
    force: bool = typer.Option(False, "--force", help="Overwrite existing config."),
) -> None:
    """[bold cyan]Initialize[/] a changelog.config.toml interactively."""
    config_path = Path("changelog.config.toml")
    if config_path.exists() and not force:
        console.print(
            "[yellow]changelog.config.toml already exists.[/] "
            "Use --force to overwrite."
        )
        raise typer.Exit()
 
    provider = typer.prompt(
        "LLM provider",
        default="anthropic",
        show_choices=True,
        type=typer.Choice(["anthropic", "openai", "ollama", "azure"]),
    )
    model_defaults = {
        "anthropic": "claude-haiku-4-5",
        "openai": "gpt-4o",
        "ollama": "llama3",
        "azure": "gpt-4",
    }
    model = typer.prompt("Model", default=model_defaults[provider])
    output = typer.prompt("Output file", default="CHANGELOG.md")
 
    toml_content = f"""# changelog-ai configuration
# Generated by `changelog-ai init`
 
[changelog]
output = "{output}"
format = "markdown"
 
[llm]
provider = "{provider}"
model = "{model}"
temperature = 0.3
max_tokens = 2048
cache = true
 
[grouper]
min_score = 0.2
merge_related = true
 
[formatter]
show_sha = true
sha_length = 7
use_emoji = true
show_authors = false
 
[publishers.file]
enabled = true
path = "{output}"
mode = "prepend"
 
[publishers.github]
enabled = false
 
[publishers.slack]
enabled = false
"""
    config_path.write_text(toml_content)
    console.print(f"[green]✓[/] Created [bold]{config_path}[/]")

 
 
# ──────────────────────────────────────────────────────────────────────────────
# info
# ──────────────────────────────────────────────────────────────────────────────
 
@app.command()
def info(
    repo: Path = typer.Option(Path("."), "--repo", "-r"),
) -> None:
    """Show repo [bold]info[/] and detected tags."""
    from changelog_ai.git.reader import GitReader
 
    try:
        reader = GitReader(repo)
    except ValueError as exc:
        err_console.print(f"[bold red]{exc}[/]")
        raise typer.Exit(1)
 
    tags = reader.get_tags()[:5]
    remote_url = reader.get_remote_url()
    branch = reader.get_current_branch()
 
    table = Table(title="Repository Info", show_header=False, box=None)
    table.add_row("[bold]Branch[/]", branch)
    table.add_row("[bold]Remote[/]", remote_url or "[dim]n/a[/]")
    table.add_row("[bold]Tags (latest 5)[/]", ", ".join(t.name for t in tags) or "[dim]none[/]")
    console.print(table)
 
 
if __name__ == "__main__":
    app()