"""
LLM provider abstraction.

Both Anthropic and OpenAI are supported. Each provider implements:
- write(system, user_message, max_tokens) -> str
- run_tool_loop(system, user_message, tools, execute_tool_fn, max_iterations, on_tool_call) -> str

The abstraction normalizes the differences between Anthropic's content-block API
(with cache_control) and OpenAI's chat completions API (with auto-caching).
"""
from __future__ import annotations
from typing import Callable, Any, Protocol


class LLMProvider(Protocol):
    name: str
    model: str

    def write(self, system_blocks: list[dict], user_message: str,
              max_tokens: int) -> str:
        """Single-turn generation, no tools."""
        ...

    def run_tool_loop(
        self,
        system_blocks: list[dict],
        user_message: str,
        tools: list[dict],
        execute_tool_fn: Callable[[str, dict], str],
        max_iterations: int,
        max_tokens: int,
        on_tool_call: Callable[[str, dict], None] | None = None,
    ) -> str:
        """Agentic loop with tool calling; returns final assistant text."""
        ...


def get_provider(provider_name: str, api_key: str, model: str) -> LLMProvider:
    """Factory — returns the right provider instance."""
    if provider_name == "anthropic":
        from .anthropic_provider import AnthropicProvider
        return AnthropicProvider(api_key=api_key, model=model)
    elif provider_name == "openai":
        from .openai_provider import OpenAIProvider
        return OpenAIProvider(api_key=api_key, model=model)
    else:
        raise ValueError(f"Unknown provider: {provider_name}")
