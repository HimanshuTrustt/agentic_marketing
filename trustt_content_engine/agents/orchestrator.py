from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from config import Config
from agents.researcher import run_research
from agents.writer import plan_content, write_article, write_cold_email, write_linkedin_post
from utils.file_manager import save_run_outputs, load_existing_research
from utils.logger import log_phase


@dataclass
class RunResult:
    run_id: str
    output_dir: Path
    research_brief: str
    content_plan: str
    article: str
    cold_email: str
    linkedin_post: str


def run(
    topic: str,
    audience: str,
    config: Config,
    skip_research: bool = False,
    output_dir_override: Path | None = None,
    progress_callback: Callable[[str], None] | None = None,
) -> RunResult:
    """
    Main orchestration entry point. Runs all 5 phases sequentially.
    Returns a RunResult with all generated content and output paths.
    """
    def progress(msg: str) -> None:
        if progress_callback:
            progress_callback(msg)

    # Load company context (the static cached block)
    company_context = config.company_context_path.read_text(encoding='utf-8')

    # Determine output directory
    from utils.file_manager import make_run_dir
    output_dir = output_dir_override or make_run_dir(config.output_dir, topic)

    # ── Phase 1: Research ────────────────────────────────────────────────────
    log_phase("Research", topic, audience)
    progress("Phase 1/5 — Research: Searching the web...")

    if skip_research:
        research_brief = load_existing_research(output_dir)
        if research_brief:
            progress(f"  Loaded existing research from {output_dir}")
        else:
            progress("  No existing research found, running fresh research...")
            skip_research = False

    if not skip_research:
        research_brief = run_research(
            topic=topic,
            audience=audience,
            company_context=company_context,
            config=config,
            progress_callback=progress,
        )

    progress("  Research complete.")

    # ── Phase 2: Planning ────────────────────────────────────────────────────
    log_phase("Planning", topic, audience)
    progress("Phase 2/5 — Planning: Building content plan...")

    content_plan = plan_content(
        topic=topic,
        audience=audience,
        research_brief=research_brief,
        company_context=company_context,
        config=config,
    )
    progress("  Content plan ready.")

    # ── Phase 3: Article ─────────────────────────────────────────────────────
    log_phase("Article", topic, audience)
    progress(f"Phase 3/5 — Writing article ({config.article_min_words}-{config.article_max_words} words)...")

    article = write_article(
        topic=topic,
        audience=audience,
        research_brief=research_brief,
        content_plan=content_plan,
        company_context=company_context,
        config=config,
    )
    progress("  Article written.")

    # ── Phase 4: Cold Email ──────────────────────────────────────────────────
    log_phase("Cold Email", topic, audience)
    progress("Phase 4/5 — Writing cold email...")

    cold_email = write_cold_email(
        topic=topic,
        audience=audience,
        research_brief=research_brief,
        content_plan=content_plan,
        company_context=company_context,
        config=config,
    )
    progress("  Cold email written.")

    # ── Phase 5: LinkedIn Post ───────────────────────────────────────────────
    log_phase("LinkedIn", topic, audience)
    progress("Phase 5/5 — Writing LinkedIn post...")

    linkedin_post = write_linkedin_post(
        topic=topic,
        audience=audience,
        article_text=article,
        content_plan=content_plan,
        company_context=company_context,
        config=config,
    )
    progress("  LinkedIn post written.")

    # ── Save all outputs ─────────────────────────────────────────────────────
    run_id = output_dir.name
    save_run_outputs(
        output_dir=output_dir,
        research_brief=research_brief,
        content_plan=content_plan,
        article=article,
        cold_email=cold_email,
        linkedin_post=linkedin_post,
        topic=topic,
        audience=audience,
    )

    return RunResult(
        run_id=run_id,
        output_dir=output_dir,
        research_brief=research_brief,
        content_plan=content_plan,
        article=article,
        cold_email=cold_email,
        linkedin_post=linkedin_post,
    )
