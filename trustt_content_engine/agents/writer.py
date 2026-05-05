from __future__ import annotations

from config import Config
from llm import get_provider
from prompts.system_prompts import (
    build_planning_system,
    build_article_system,
    build_email_system,
    build_linkedin_system,
)
from prompts.templates import (
    planning_user_message,
    article_user_message,
    email_user_message,
    linkedin_user_message,
)
from skills.skill_loader import (
    load_skills_for_article,
    load_skills_for_email,
    load_skills_for_linkedin,
)


def _provider(config: Config):
    return get_provider(config.provider, config.api_key, config.model)


def plan_content(topic: str, audience: str, research_brief: str,
                 company_context: str, config: Config) -> str:
    system = build_planning_system(company_context, audience)
    user_msg = planning_user_message(topic, audience, research_brief)
    return _provider(config).write(system, user_msg, max_tokens=2048)


def write_article(topic: str, audience: str, research_brief: str,
                  content_plan: str, company_context: str, config: Config) -> str:
    skill_guidance = load_skills_for_article(config.marketingskills_dir)
    system = build_article_system(
        company_context=company_context,
        skill_guidance=skill_guidance,
        audience=audience,
        word_range=(config.article_min_words, config.article_max_words),
    )
    user_msg = article_user_message(
        topic=topic, audience=audience,
        research_brief=research_brief, content_plan=content_plan,
        min_words=config.article_min_words, max_words=config.article_max_words,
    )
    return _provider(config).write(system, user_msg, max_tokens=config.max_tokens)


def write_cold_email(topic: str, audience: str, research_brief: str,
                     content_plan: str, company_context: str, config: Config) -> str:
    skill_guidance = load_skills_for_email(config.marketingskills_dir)
    system = build_email_system(
        company_context=company_context,
        skill_guidance=skill_guidance,
        audience=audience,
    )
    user_msg = email_user_message(topic, audience, research_brief, content_plan)
    return _provider(config).write(system, user_msg, max_tokens=1024)


def write_linkedin_post(topic: str, audience: str, article_text: str,
                        content_plan: str, company_context: str,
                        config: Config) -> str:
    skill_guidance = load_skills_for_linkedin(config.marketingskills_dir)
    system = build_linkedin_system(
        company_context=company_context,
        skill_guidance=skill_guidance,
        audience=audience,
        word_range=(config.linkedin_min_words, config.linkedin_max_words),
    )
    article_summary = article_text[:2500] + ("\n\n[... article continues]" if len(article_text) > 2500 else "")
    user_msg = linkedin_user_message(
        topic=topic, audience=audience,
        article_summary=article_summary, content_plan=content_plan,
        min_words=config.linkedin_min_words, max_words=config.linkedin_max_words,
    )
    return _provider(config).write(system, user_msg, max_tokens=2048)
