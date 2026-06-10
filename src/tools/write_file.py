from tools.base import ToolDefinition
from tools.workspace import resolve_workspace_path


def write_file(path: str, content: str) -> str:
    target = resolve_workspace_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Wrote file: {path}"


WRITE_FILE_TOOL = ToolDefinition(
    name="write_file",
    description="Create or overwrite a text file in the agent workspace.",
    parameters={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "File path relative to the agent workspace.",
            },
            "content": {
                "type": "string",
                "description": "Full file content to write.",
            },
        },
        "required": ["path", "content"],
    },
    handler=write_file,
)
