from __future__ import annotations
from typing import Callable
import anthropic


class AnthropicProvider:
    name = "anthropic"

    def __init__(self, api_key: str, model: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model

    def _extract_text(self, content_blocks: list) -> str:
        texts = []
        for block in content_blocks:
            if hasattr(block, "type") and block.type == "text":
                texts.append(block.text)
        return "\n\n".join(texts).strip()

    def write(self, system_blocks: list[dict], user_message: str,
              max_tokens: int) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system_blocks,
            messages=[{"role": "user", "content": user_message}],
        )
        return self._extract_text(response.content)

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
        messages: list[dict] = [{"role": "user", "content": user_message}]
        iteration = 0

        while iteration < max_iterations:
            iteration += 1
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_blocks,
                tools=tools,
                messages=messages,
            )

            if response.stop_reason == "end_turn":
                return self._extract_text(response.content)

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        if on_tool_call:
                            on_tool_call(block.name, dict(block.input))
                        result = execute_tool_fn(block.name, dict(block.input))
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                        })
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": tool_results})
            else:
                # max_tokens or other stop reason
                return self._extract_text(response.content) or f"[Stopped: {response.stop_reason}]"

        return "[Max iterations reached without final answer]"
