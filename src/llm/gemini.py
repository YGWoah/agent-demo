import os
from dataclasses import dataclass

from google import genai
from google.genai import types

from agent.system_prompt import SYSTEM_PROMPT
from tools.base import ToolCall, ToolDefinition


@dataclass(frozen=True)
class LLMMessage:
    role: str
    text: str | None = None
    parts: list[types.Part] | None = None


class GeminiLLM:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        system_instruction: str = SYSTEM_PROMPT,
    ) -> None:
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Missing GEMINI_API_KEY environment variable.")

        self._client = genai.Client(api_key=api_key)
        self._model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self._system_instruction = system_instruction

    def generate(
        self,
        messages: list[LLMMessage],
        tools: list[ToolDefinition] | None = None,
    ) -> "LLMResponse":
        response = self._client.models.generate_content(
            model=self._model,
            contents=[
                types.Content(
                    role=message.role,
                    parts=message.parts or [types.Part(text=message.text or "")],
                )
                for message in messages
            ],
            config=self._build_config(tools),
        )
        tool_calls = [
            ToolCall(name=call.name or "", args=dict(call.args or {}))
            for call in response.function_calls or []
        ]

        return LLMResponse(
            text="" if tool_calls else response.text or "",
            tool_calls=tool_calls,
        )

    def _build_config(
        self,
        tools: list[ToolDefinition] | None,
    ) -> types.GenerateContentConfig:
        declarations = [
            types.FunctionDeclaration(
                name=tool.name,
                description=tool.description,
                parametersJsonSchema=tool.parameters,
            )
            for tool in tools or []
        ]

        config_args: dict[str, object] = {
            "systemInstruction": self._system_instruction,
        }
        if declarations:
            config_args["tools"] = [types.Tool(functionDeclarations=declarations)]

        return types.GenerateContentConfig(**config_args)

    def tool_calls_message(self, tool_calls: list[ToolCall]) -> LLMMessage:
        return LLMMessage(
            role="model",
            parts=[
                types.Part.from_function_call(name=tool_call.name, args=tool_call.args)
                for tool_call in tool_calls
            ],
        )

    def tool_results_message(self, results: list["ToolResult"]) -> LLMMessage:
        return LLMMessage(
            role="user",
            parts=[
                types.Part.from_function_response(
                    name=result.name,
                    response={"result": result.result},
                )
                for result in results
            ],
        )


@dataclass(frozen=True)
class LLMResponse:
    text: str
    tool_calls: list[ToolCall]


@dataclass(frozen=True)
class ToolResult:
    name: str
    result: str
