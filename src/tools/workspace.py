import os
from pathlib import Path

DEFAULT_WORKSPACE_PATH = Path.cwd() / "wrokspace"


def workspace_path() -> Path:
    return Path(os.getenv("AGENT_WORKSPACE_PATH", DEFAULT_WORKSPACE_PATH)).resolve()


def resolve_workspace_path(path: str) -> Path:
    workspace = workspace_path()
    target = (workspace / path).resolve()
    if workspace not in [target, *target.parents]:
        raise ValueError(f"Path is outside the agent workspace: {path}")
    return target
