from __future__ import annotations
from typing import Callable

from config import Config
from llm import get_provider
from tools.tavily_search import TOOL_DEFINITIONS, execute_tool
from prompts.system_prompts import build_research_system
from prompts.templates import research_user_message


def run_research(
    topic: str,
    audience: str,
    company_context: str,
    config: Config,
    progress_callback: Callable[[str], None] | None = None,
) -> str:
    """Run research phase via the configured LLM provider with tool calling."""
    provider = get_provider(config.provider, config.api_key, config.model)
    system = build_research_system(company_context, audience)
    user_msg = research_user_message(topic, audience)

    search_count = {"n": 0}

    def execute(tool_name: str, tool_input: dict) -> str:
        return execute_tool(
            tool_name=tool_name,
            tool_input=tool_input,
            api_key=config.tavily_api_key,
            max_results=config.tavily_max_results,
        )

    def on_tool(tool_name: str, tool_input: dict) -> None:
        search_count["n"] += 1
        if progress_callback:
            query = tool_input.get("query", "")
            progress_callback(f"Search {search_count['n']}: [{tool_name}] {query[:80]}")

    return provider.run_tool_loop(
        system_blocks=system,
        user_message=user_msg,
        tools=TOOL_DEFINITIONS,
        execute_tool_fn=execute,
        max_iterations=config.max_searches + 5,
        max_tokens=config.research_max_tokens,
        on_tool_call=on_tool,
    )
