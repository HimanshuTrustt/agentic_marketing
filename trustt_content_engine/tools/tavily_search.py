from __future__ import annotations
import json
from typing import Any
from tavily import TavilyClient


def _make_client(api_key: str) -> TavilyClient:
    return TavilyClient(api_key=api_key)


def _format_results(results: list[dict]) -> str:
    """Format Tavily results into a clean markdown string for Claude to read."""
    if not results:
        return "No results found."
    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f"### Result {i}: {r.get('title', 'No title')}")
        lines.append(f"**URL**: {r.get('url', '')}")
        lines.append(f"**Published**: {r.get('published_date', 'Unknown')}")
        lines.append(f"\n{r.get('content', '')}\n")
    return "\n".join(lines)


def search_web(query: str, api_key: str, search_depth: str = "basic",
               topic: str = "general", max_results: int = 8) -> str:
    """General web search — news, industry publications, fintech blogs."""
    client = _make_client(api_key)
    try:
        response = client.search(
            query=query,
            search_depth=search_depth,
            topic=topic,
            max_results=max_results,
            include_answer=True,
        )
        output = []
        if response.get("answer"):
            output.append(f"**Summary**: {response['answer']}\n")
        output.append(_format_results(response.get("results", [])))
        return "\n".join(output)
    except Exception as e:
        return f"Search failed: {e}"


def search_news(query: str, api_key: str, days_back: int = 90,
                max_results: int = 8) -> str:
    """Time-filtered news search — banking tech, regulatory, AI in finance."""
    client = _make_client(api_key)
    try:
        response = client.search(
            query=query,
            search_depth="advanced",
            topic="news",
            days=days_back,
            max_results=max_results,
            include_answer=True,
        )
        output = []
        if response.get("answer"):
            output.append(f"**Summary**: {response['answer']}\n")
        output.append(_format_results(response.get("results", [])))
        return "\n".join(output)
    except Exception as e:
        return f"News search failed: {e}"


def search_reddit(query: str, api_key: str,
                  subreddits: list[str] | None = None,
                  max_results: int = 8) -> str:
    """Search Reddit discussions — r/fintech, r/banking, r/machinelearning, etc."""
    client = _make_client(api_key)
    if subreddits:
        sub_list = " OR ".join(f"site:reddit.com/r/{s}" for s in subreddits)
        full_query = f"{query} ({sub_list})"
    else:
        full_query = f"{query} site:reddit.com/r/fintech OR site:reddit.com/r/banking OR site:reddit.com/r/personalfinance"
    try:
        response = client.search(
            query=full_query,
            search_depth="basic",
            topic="general",
            max_results=max_results,
        )
        output = ["**Reddit Community Discussions:**\n"]
        output.append(_format_results(response.get("results", [])))
        return "\n".join(output)
    except Exception as e:
        return f"Reddit search failed: {e}"


TOOL_DEFINITIONS = [
    {
        "name": "search_web",
        "description": (
            "Search the web for news, articles, and information on any topic. "
            "Best for general information, industry publications, fintech news sites, "
            "analyst reports, and company announcements. Use for broad topic research."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query. Be specific for better results."
                },
                "search_depth": {
                    "type": "string",
                    "enum": ["basic", "advanced"],
                    "description": "Use 'advanced' for deeper results on critical searches (costs 2 credits vs 1)."
                },
                "topic": {
                    "type": "string",
                    "enum": ["general", "news", "finance"],
                    "description": "Topic category to optimize search ranking."
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "search_news",
        "description": (
            "Search specifically for RECENT news articles from major publications. "
            "Use for: banking technology news, regulatory changes, AI in finance, "
            "competitor announcements, industry reports from last 90 days. "
            "Prefer this over search_web when recency matters."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The news search query."
                },
                "days_back": {
                    "type": "integer",
                    "description": "How many days back to search. Default 90. Use 30 for very recent news.",
                    "default": 90
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "search_reddit",
        "description": (
            "Search Reddit for candid community discussions, practitioner opinions, "
            "and real-world perspectives from banking/fintech professionals. "
            "Use for understanding what practitioners actually think about a topic, "
            "pain points, and authentic industry sentiment. "
            "Great for r/fintech, r/banking, r/investing, r/machinelearning."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query for Reddit discussions."
                },
                "subreddits": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Specific subreddits to search, e.g. ['fintech', 'banking', 'MachineLearning']. Leave empty for automatic relevant subreddits."
                }
            },
            "required": ["query"]
        }
    }
]


def execute_tool(tool_name: str, tool_input: dict[str, Any], api_key: str,
                 max_results: int = 8) -> str:
    """Dispatch a tool call from Claude to the correct search function."""
    if tool_name == "search_web":
        return search_web(
            query=tool_input["query"],
            api_key=api_key,
            search_depth=tool_input.get("search_depth", "basic"),
            topic=tool_input.get("topic", "general"),
            max_results=max_results,
        )
    elif tool_name == "search_news":
        return search_news(
            query=tool_input["query"],
            api_key=api_key,
            days_back=tool_input.get("days_back", 90),
            max_results=max_results,
        )
    elif tool_name == "search_reddit":
        return search_reddit(
            query=tool_input["query"],
            api_key=api_key,
            subreddits=tool_input.get("subreddits"),
            max_results=max_results,
        )
    else:
        return f"Unknown tool: {tool_name}"
