#!/usr/bin/env python3
"""
TRUSTT Content Engine
Generates article, cold email, and LinkedIn post from a topic using agentic web research.

Usage:
    python main.py --topic "AI-driven compliance automation for banks" --audience CFO
"""
from __future__ import annotations
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.rule import Rule
from rich.text import Text

# Add project root to path so all imports work
sys.path.insert(0, str(Path(__file__).parent))

from config import load_config
from agents.orchestrator import run

console = Console()

AUDIENCES = ["CXO", "CFO", "CTO", "CEO"]


def _validate_config(config) -> list[str]:
    """Check that required API keys and paths are set."""
    issues = []
    if not config.api_key:
        env_var = "ANTHROPIC_API_KEY" if config.provider == "anthropic" else "OPENAI_API_KEY"
        issues.append(f"{env_var} is not set in .env (required for provider '{config.provider}')")
    if not config.tavily_api_key:
        issues.append("TAVILY_API_KEY is not set in .env")
    if not config.company_context_path.exists():
        issues.append(f"Company context not found: {config.company_context_path}")
    else:
        context_text = config.company_context_path.read_text()
        if "[ADD" in context_text or "[Describe" in context_text:
            issues.append(
                "context/trustt_company_context.md still has placeholder text. "
                "Fill in your company details before running."
            )
    return issues


@click.command()
@click.option(
    '--topic', '-t', required=True,
    help='The content topic, e.g. "AI-driven compliance automation for banks"'
)
@click.option(
    '--audience', '-a',
    default='CXO',
    type=click.Choice(AUDIENCES, case_sensitive=False),
    show_default=True,
    help='Target audience role at the bank'
)
@click.option(
    '--skip-research', is_flag=True, default=False,
    help='Reuse existing research_brief.md if a run for this topic already exists today'
)
@click.option(
    '--output-dir', default=None,
    help='Override the output directory (default: output/YYYY-MM-DD_topic-slug/)'
)
@click.option(
    '--provider', default=None,
    type=click.Choice(['anthropic', 'openai'], case_sensitive=False),
    help='LLM provider to use (default: from config.yaml)'
)
@click.option(
    '--model', default=None,
    help='Model to use (default: provider default from config.yaml)'
)
def main(topic: str, audience: str, skip_research: bool, output_dir: str | None,
         provider: str | None, model: str | None) -> None:
    """TRUSTT Content Engine — agentic content generation for banking executives."""

    console.print(Panel.fit(
        "[bold cyan]TRUSTT Content Engine[/bold cyan]\n"
        "Researches the web → Writes article, cold email, LinkedIn post",
        border_style="cyan"
    ))
    console.print()

    # Load and validate config
    try:
        config = load_config(provider=provider, model=model)
    except Exception as e:
        console.print(f"[red]Failed to load config: {e}[/red]")
        sys.exit(1)

    issues = _validate_config(config)
    if issues:
        console.print("[red bold]Configuration issues found:[/red bold]")
        for issue in issues:
            console.print(f"  [red]• {issue}[/red]")
        console.print()
        console.print("See [cyan].env.example[/cyan] and [cyan]context/trustt_company_context.md[/cyan]")
        sys.exit(1)

    console.print(f"[bold]Topic:[/bold] {topic}")
    console.print(f"[bold]Audience:[/bold] Bank {audience}s")
    console.print(f"[bold]Provider:[/bold] {config.provider}")
    console.print(f"[bold]Model:[/bold] {config.model}")
    console.print()

    output_dir_path = Path(output_dir) if output_dir else None

    progress_messages = []

    def on_progress(msg: str) -> None:
        progress_messages.append(msg)
        console.print(f"  [dim]{msg}[/dim]")

    try:
        console.print(Rule("[bold]Running Content Engine[/bold]"))
        console.print()

        result = run(
            topic=topic,
            audience=audience,
            config=config,
            skip_research=skip_research,
            output_dir_override=output_dir_path,
            progress_callback=on_progress,
        )

        console.print()
        console.print(Rule("[bold green]Done[/bold green]"))
        console.print()
        console.print(Panel(
            f"[bold]Output directory:[/bold] {result.output_dir}\n\n"
            f"[green]✓[/green] research_brief.md\n"
            f"[green]✓[/green] content_plan.md\n"
            f"[green]✓[/green] article.md\n"
            f"[green]✓[/green] cold_email.md\n"
            f"[green]✓[/green] linkedin_post.md",
            title="[bold green]Content Generated[/bold green]",
            border_style="green"
        ))

        # Print quick previews
        console.print()
        console.print(Rule("[dim]Quick Previews[/dim]"))

        _preview("Article (first 300 chars)", result.article, 300)
        _preview("Cold Email", result.cold_email, 500)
        _preview("LinkedIn Post (first 400 chars)", result.linkedin_post, 400)

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red bold]Error: {e}[/red bold]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def _preview(title: str, content: str, max_chars: int) -> None:
    preview = content[:max_chars]
    if len(content) > max_chars:
        preview += "..."
    console.print(f"\n[bold cyan]{title}[/bold cyan]")
    console.print(preview)


if __name__ == "__main__":
    main()
