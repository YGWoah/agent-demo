from collections.abc import Callable
from dataclasses import dataclass

from agent.context import ConversationContext
from agent.permissions import PermissionPolicy
from llm.gemini import GeminiLLM, LLMMessage, ToolResult
from tools.base import ToolCall, ToolDefinition


@dataclass(frozen=True)
class AgentResponse:
    text: str
    steps_used: int


class Agent:
    def __init__(
        self,
        llm: GeminiLLM,
        tools: list[ToolDefinition],
        max_steps: int = 5,
        max_context_messages: int = 12,
        log_tools: bool = True,
        permission_policy: PermissionPolicy | None = None,
        on_tool_call: Callable[[ToolCall], None] | None = None,
        on_tool_result: Callable[[ToolCall, str], None] | None = None,
    ) -> None:
        self._llm = llm
        self._tools = tools
        self._tools_by_name = {tool.name: tool for tool in tools}
        self._max_steps = max_steps
        self._context = ConversationContext(max_messages=max_context_messages)
        self._log_tools = log_tools
        self._permission_policy = permission_policy or PermissionPolicy()
        self._on_tool_call = on_tool_call
        self._on_tool_result = on_tool_result

    def run(self, prompt: str) -> AgentResponse:
        self._context.add(LLMMessage(role="user", text=prompt))

        for step in range(1, self._max_steps + 1):
            response = self._llm.generate(self._context.snapshot(), tools=self._tools)

            if not response.tool_calls:
                self._context.add(LLMMessage(role="model", text=response.text))
                return AgentResponse(text=response.text, steps_used=step)

            tool_results = self._run_tools(response.tool_calls)
            self._context.add_many(
                [
                    self._llm.tool_calls_message(response.tool_calls),
                    self._llm.tool_results_message(tool_results),
                ]
            )

        return AgentResponse(
            text="Agent stopped: reached max tool-call steps.",
            steps_used=self._max_steps,
        )

    def clear_context(self) -> None:
        self._context = ConversationContext(max_messages=self._context.max_messages)

    def _run_tools(self, tool_calls: list[ToolCall]) -> list[ToolResult]:
        results: list[ToolResult] = []

        for tool_call in tool_calls:
            if self._on_tool_call:
                self._on_tool_call(tool_call)
            if self._log_tools:
                print(f"Calling tool: {tool_call.name}")

            tool = self._tools_by_name.get(tool_call.name)
            if not tool:
                result = f"Unknown tool: {tool_call.name}"
                results.append(
                    ToolResult(
                        name=tool_call.name,
                        result=result,
                    )
                )
                self._emit_tool_result(tool_call, result)
                continue

            permission = self._permission_policy.check(tool_call)
            if not permission.allowed:
                result = permission.reason or "Tool call denied."
                results.append(
                    ToolResult(
                        name=tool_call.name,
                        result=result,
                    )
                )
                self._emit_tool_result(tool_call, result)
                continue

            try:
                result = tool.handler(**tool_call.args)
            except Exception as error:
                result = f"Tool failed: {error}"

            results.append(ToolResult(name=tool_call.name, result=result))
            self._emit_tool_result(tool_call, result)

        return results

    def _emit_tool_result(self, tool_call: ToolCall, result: str) -> None:
        if self._on_tool_result:
            self._on_tool_result(tool_call, result)
