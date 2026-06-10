from tools.base import ToolDefinition
from tools.workspace import resolve_workspace_path


def edit_file(path: str, old_text: str, new_text: str) -> str:
    target = resolve_workspace_path(path)
    if not target.exists():
        return f"File does not exist: {path}"
    if not target.is_file():
        return f"Path is not a file: {path}"

    content = target.read_text(encoding="utf-8")
    if old_text not in content:
        return f"Text not found in file: {path}"

    target.write_text(content.replace(old_text, new_text, 1), encoding="utf-8")
    return f"Edited file: {path}"


EDIT_FILE_TOOL = ToolDefinition(
    name="edit_file",
    description="Replace the first matching text block in a workspace file.",
    parameters={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "File path relative to the agent workspace.",
            },
            "old_text": {
                "type": "string",
                "description": "Exact text to replace.",
            },
            "new_text": {
                "type": "string",
                "description": "Replacement text.",
            },
        },
        "required": ["path", "old_text", "new_text"],
    },
    handler=edit_file,
)
