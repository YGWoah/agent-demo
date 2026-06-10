from collections.abc import Callable
from dataclasses import dataclass

from tools.base import ToolCall


@dataclass(frozen=True)
class PermissionDecision:
    allowed: bool
    reason: str | None = None


class PermissionPolicy:
    def __init__(
        self,
        approval_required_tools: set[str] | None = None,
        approval_callback: Callable[[ToolCall], bool] | None = None,
    ) -> None:
        self._approval_required_tools = approval_required_tools or {
            "write_file",
            "edit_file",
            "run_command",
        }
        self._approval_callback = approval_callback or self._ask_for_approval

    def check(self, tool_call: ToolCall) -> PermissionDecision:
        if tool_call.name not in self._approval_required_tools:
            return PermissionDecision(allowed=True)

        if self._approval_callback(tool_call):
            return PermissionDecision(allowed=True)

        return PermissionDecision(
            allowed=False,
            reason=f"User denied permission to run tool: {tool_call.name}",
        )

    def _ask_for_approval(self, tool_call: ToolCall) -> bool:
        print(f"Permission required for tool: {tool_call.name}")
        print(f"Arguments: {tool_call.args}")
        answer = input("Approve? [y/N] ").strip().lower()
        return answer in {"y", "yes"}
