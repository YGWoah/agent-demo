import subprocess

from tools.base import ToolDefinition
from tools.workspace import workspace_path


def run_command(command: str) -> str:
    result = subprocess.run(
        command,
        cwd=workspace_path(),
        shell=True,
        text=True,
        capture_output=True,
        timeout=30,
    )

    output = "\n".join(
        part for part in [result.stdout.strip(), result.stderr.strip()] if part
    )
    return output or f"Command exited with code {result.returncode}."


RUN_COMMAND_TOOL = ToolDefinition(
    name="run_command",
    description="Run a shell command inside the agent workspace.",
    parameters={
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "Shell command to run.",
            }
        },
        "required": ["command"],
    },
    handler=run_command,
)
