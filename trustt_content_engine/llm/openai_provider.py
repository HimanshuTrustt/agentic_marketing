from __future__ import annotations
import json
from typing import Callable
from openai import OpenAI


class OpenAIProvider:
    name = "openai"

    def __init__(self, api_key: str, model: str):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def _system_blocks_to_text(self, system_blocks: list[dict]) -> str:
        """Flatten Anthropic-style system blocks into one OpenAI system message."""
        parts = []
        for block in system_blocks:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n\n".join(parts)

    def _convert_tools(self, anthropic_tools: list[dict]) -> list[dict]:
        """Convert Anthropic tool schema to OpenAI function-calling schema."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t["description"],
                    "parameters": t["input_schema"],
                }
            }
            for t in anthropic_tools
        ]

    def write(self, system_blocks: list[dict], user_message: str,
              max_tokens: int) -> str:
        system_text = self._system_blocks_to_text(system_blocks)
        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_text},
                {"role": "user", "content": user_message},
            ],
        )
        return (response.choices[0].message.content or "").strip()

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
        system_text = self._system_blocks_to_text(system_blocks)
        openai_tools = self._convert_tools(tools)

        messages: list[dict] = [
            {"role": "system", "content": system_text},
            {"role": "user", "content": user_message},
        ]

        iteration = 0
        while iteration < max_iterations:
            iteration += 1
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=messages,
                tools=openai_tools,
                tool_choice="auto",
            )
            choice = response.choices[0]
            msg = choice.message

            if choice.finish_reason == "stop" or not msg.tool_calls:
                return (msg.content or "").strip()

            if msg.tool_calls:
                # Append assistant message with tool calls
                messages.append({
                    "role": "assistant",
                    "content": msg.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            }
                        } for tc in msg.tool_calls
                    ]
                })
                # Execute each tool call and append results
                for tc in msg.tool_calls:
                    try:
                        args = json.loads(tc.function.arguments)
                    except json.JSONDecodeError:
                        args = {}
                    if on_tool_call:
                        on_tool_call(tc.function.name, args)
                    result = execute_tool_fn(tc.function.name, args)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result,
                    })

        return "[Max iterations reached without final answer]"
