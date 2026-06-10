from tools.base import ToolDefinition
from tools.workspace import resolve_workspace_path


def read_file(path: str) -> str:
    target = resolve_workspace_path(path)
    if not target.exists():
        return f"File does not exist: {path}"
    if not target.is_file():
        return f"Path is not a file: {path}"

    return target.read_text(encoding="utf-8")


READ_FILE_TOOL = ToolDefinition(
    name="read_file",
    description="Read a UTF-8 text file from the agent workspace.",
    parameters={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "File path relative to the agent workspace.",
            }
        },
        "required": ["path"],
    },
    handler=read_file,
)
