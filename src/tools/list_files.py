from tools.base import ToolDefinition
from tools.workspace import resolve_workspace_path, workspace_path


def list_files(path: str = ".") -> str:
    workspace = workspace_path()
    target = resolve_workspace_path(path)
    if not target.exists():
        return f"Path does not exist: {path}"
    if not target.is_dir():
        return f"Path is not a directory: {path}"

    files = sorted(
        item.relative_to(workspace).as_posix()
        for item in target.iterdir()
        if not item.name.startswith(".")
    )
    return "\n".join(files) or "No files found."


LIST_FILES_TOOL = ToolDefinition(
    name="list_files",
    description="List files and folders in the agent workspace.",
    parameters={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Directory path relative to the agent workspace.",
            }
        },
    },
    handler=list_files,
)
