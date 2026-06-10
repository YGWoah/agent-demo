from tools.base import ToolDefinition
from tools.workspace import workspace_path


def search_files(query: str) -> str:
    matches: list[str] = []
    workspace = workspace_path()

    for path in workspace.rglob("*"):
        if not path.is_file() or path.name.startswith("."):
            continue

        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue

        for line_number, line in enumerate(lines, start=1):
            if query.lower() in line.lower():
                relative_path = path.relative_to(workspace).as_posix()
                matches.append(f"{relative_path}:{line_number}: {line}")

    return "\n".join(matches) or "No matches found."


SEARCH_FILES_TOOL = ToolDefinition(
    name="search_files",
    description="Search text files in the agent workspace.",
    parameters={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Text to search for.",
            }
        },
        "required": ["query"],
    },
    handler=search_files,
)
