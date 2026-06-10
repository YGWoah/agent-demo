import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Confirm

from agent.agent import Agent
from agent.permissions import PermissionPolicy
from llm.gemini import GeminiLLM
from tools.base import ToolCall
from tools.files import FILE_TOOLS

console = Console()


def main() -> None:
    load_dotenv()

    agent = build_agent()
    if len(sys.argv) > 1:
        run_prompt(agent, " ".join(sys.argv[1:]))
        return

    run_interactive(agent)


def build_agent() -> Agent:
    return Agent(
        llm=GeminiLLM(),
        tools=FILE_TOOLS,
        log_tools=False,
        permission_policy=PermissionPolicy(approval_callback=ask_for_approval),
        on_tool_call=log_tool_call,
        on_tool_result=log_tool_result,
    )


def run_interactive(agent: Agent) -> None:
    console.print(Panel.fit("Agent Demo\nType your question. Use /exit to quit."))

    while True:
        prompt = console.input("[bold cyan]> [/bold cyan]").strip()
        if not prompt:
            continue

        if prompt in {"/exit", "/quit"}:
            console.print("[dim]Goodbye.[/dim]")
            return
        if prompt == "/clear":
            agent.clear_context()
            console.print("[green]Conversation context cleared.[/green]")
            continue
        if prompt == "/help":
            show_help()
            continue

        run_prompt(agent, prompt)


def run_prompt(agent: Agent, prompt: str) -> None:
    console.print(Panel(prompt, title="You", border_style="cyan"))
    response = agent.run(prompt)
    console.print(Panel(Markdown(response.text), title="Agent", border_style="green"))


def show_help() -> None:
    console.print(
        Panel(
            "/help  Show commands\n"
            "/clear Reset conversation context\n"
            "/exit  Quit the app\n"
            "/quit  Quit the app",
            title="Commands",
            border_style="blue",
        )
    )


def ask_for_approval(tool_call: ToolCall) -> bool:
    console.print(
        Panel(
            f"[bold]Tool:[/bold] {tool_call.name}\n"
            f"[bold]Arguments:[/bold] {tool_call.args}",
            title="Permission Required",
            border_style="yellow",
        )
    )
    return Confirm.ask("Approve?", default=False)


def log_tool_call(tool_call: ToolCall) -> None:
    console.print(f"[yellow]Calling tool:[/yellow] {tool_call.name}")


def log_tool_result(tool_call: ToolCall, result: str) -> None:
    preview = result if len(result) <= 500 else f"{result[:500]}..."
    console.print(
        Panel(
            preview,
            title=f"Tool result: {tool_call.name}",
            border_style="magenta",
        )
    )


if __name__ == "__main__":
    main()
