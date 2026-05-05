from __future__ import annotations


def research_user_message(topic: str, audience: str) -> str:
    return (
        f"Research the following topic for a banking content marketing campaign:\n\n"
        f"**Topic**: {topic}\n"
        f"**Target audience**: Bank {audience}s\n\n"
        "Search for recent news, trends, statistics, expert opinions, and what banking professionals "
        "are discussing about this topic. Focus on the banking and financial services context. "
        "Also search for what TRUSTT's competitors or peers in banking technology are doing in this space.\n\n"
        "Use multiple searches from different angles to build a comprehensive picture."
    )


def planning_user_message(topic: str, audience: str, research_brief: str) -> str:
    return (
        f"Based on the following research, create a content plan for:\n"
        f"**Topic**: {topic}\n"
        f"**Audience**: Bank {audience}s\n\n"
        f"## Research Brief\n\n{research_brief}\n\n"
        "Create the content plan now."
    )


def article_user_message(topic: str, audience: str,
                          research_brief: str, content_plan: str,
                          min_words: int, max_words: int) -> str:
    return (
        f"Write a {min_words}-{max_words} word article on this topic for bank {audience}s:\n\n"
        f"**Topic**: {topic}\n\n"
        f"## Content Plan\n\n{content_plan}\n\n"
        f"## Research Brief (use these facts, stats, and insights)\n\n{research_brief}\n\n"
        "Write the full article now. Use the research to make it specific and credible. "
        "Follow the content plan's thesis and structure. Position TRUSTT naturally."
    )


def email_user_message(topic: str, audience: str,
                        research_brief: str, content_plan: str) -> str:
    return (
        f"Write a cold email for TRUSTT targeting bank {audience}s on this topic:\n\n"
        f"**Topic**: {topic}\n\n"
        f"## Content Plan (use the email hook from here)\n\n{content_plan}\n\n"
        f"## Research Brief (pick the most compelling data point for the opening)\n\n{research_brief}\n\n"
        "Write the cold email now."
    )


def linkedin_user_message(topic: str, audience: str,
                           article_summary: str, content_plan: str,
                           min_words: int, max_words: int) -> str:
    return (
        f"Write a {min_words}-{max_words} word LinkedIn post on this topic:\n\n"
        f"**Topic**: {topic}\n"
        f"**Audience**: Bank {audience}s\n\n"
        f"## Content Plan (use the LinkedIn hook from here)\n\n{content_plan}\n\n"
        f"## Article Summary (use the key insights)\n\n{article_summary}\n\n"
        "Write the LinkedIn post now."
    )
