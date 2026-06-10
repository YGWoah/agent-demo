import sys

from dotenv import load_dotenv

from llm.gemini import GeminiLLM, LLMMessage, ToolResult
from tools.files import FILE_TOOLS

MAX_AGENT_STEPS = 5


def main() -> None:
    load_dotenv()

    prompt = " ".join(sys.argv[1:]) or "Say hello in one short sentence."
    llm = GeminiLLM()
    messages = [LLMMessage(role="user", text=prompt)]

    for _ in range(MAX_AGENT_STEPS):
        response = llm.generate(messages, tools=FILE_TOOLS)

        if not response.tool_calls:
            print(response.text)
            return

        messages.append(llm.tool_calls_message(response.tool_calls))
        messages.append(llm.tool_results_message(run_tools(response.tool_calls)))

    print("Agent stopped: reached max tool-call steps.")


def run_tools(tool_calls: list) -> list[ToolResult]:
    tools_by_name = {tool.name: tool for tool in FILE_TOOLS}
    results: list[ToolResult] = []

    for tool_call in tool_calls:
        tool = tools_by_name.get(tool_call.name)
        if not tool:
            results.append(
                ToolResult(
                    name=tool_call.name,
                    result=f"Unknown tool: {tool_call.name}",
                )
            )
            continue

        try:
            result = tool.handler(**tool_call.args)
        except Exception as error:
            result = f"Tool failed: {error}"

        results.append(ToolResult(name=tool_call.name, result=result))

    return results


if __name__ == "__main__":
    main()
