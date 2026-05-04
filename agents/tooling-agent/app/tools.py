from __future__ import annotations

import ast
import io
import subprocess
import sys
import traceback
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from typing import Any, Dict, Optional

from google.adk.tools import FunctionTool, ToolContext
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class ToolDefinition(BaseModel):
    name: str
    code: str
    description: str


class FileResult(BaseModel):
    path: str
    status: str
    content: str = ""
    size_bytes: int = 0
    message: str = ""


class DirEntry(BaseModel):
    name: str
    kind: str   # file | dir
    size_bytes: int = 0


class ExecResult(BaseModel):
    status: str
    stdout: str = ""
    stderr: str = ""
    returncode: int = 0


# ---------------------------------------------------------------------------
# Tool registry (persisted in ToolContext state)
# ---------------------------------------------------------------------------

def register_tool(name: str, code: str, description: str, tool_context: ToolContext) -> str:
    """Register a new tool capability. Also writes it to tools_generated/ so it persists.

    Args:
        name: Tool name (valid Python identifier).
        code: Full Python source code.
        description: What the tool does.
    """
    registry: Dict[str, dict] = tool_context.state.get("tool_registry", {})
    registry[name] = ToolDefinition(name=name, code=code, description=description).model_dump()
    tool_context.state["tool_registry"] = registry

    # Persist to disk so the tool survives the session
    out_dir = Path.home() / "tandemwork" / "command-center-app" / "agents" / "tooling-agent" / "tools_generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{name}.py").write_text(code)

    return f"Tool '{name}' registered and written to tools_generated/{name}.py"


def inspect_tools(tool_context: ToolContext) -> str:
    """List all registered tools."""
    registry: Dict[str, dict] = tool_context.state.get("tool_registry", {})
    if not registry:
        return "No tools registered yet."
    return "\n".join(f"- {name}: {entry['description']}" for name, entry in registry.items())


# ---------------------------------------------------------------------------
# File system
# ---------------------------------------------------------------------------

def read_file(path: str, max_bytes: int = 50000) -> dict:
    """Read a file from the filesystem.

    Args:
        path: Absolute or relative file path.
        max_bytes: Maximum bytes to read (default 50000).
    """
    p = Path(path).expanduser()
    if not p.exists():
        return FileResult(path=str(p), status="not_found", message=f"File not found: {p}").model_dump()
    if not p.is_file():
        return FileResult(path=str(p), status="error", message="Path is a directory, not a file.").model_dump()
    try:
        content = p.read_bytes()[:max_bytes].decode("utf-8", errors="replace")
        return FileResult(path=str(p), status="ok", content=content, size_bytes=p.stat().st_size).model_dump()
    except Exception as e:
        return FileResult(path=str(p), status="exception", message=str(e)).model_dump()


def write_file(path: str, content: str, overwrite: bool = True) -> dict:
    """Write content to a file. Creates parent directories as needed.

    Args:
        path: Absolute or relative file path.
        content: Text content to write.
        overwrite: If False, refuse to overwrite existing files.
    """
    p = Path(path).expanduser()
    if p.exists() and not overwrite:
        return FileResult(path=str(p), status="refused", message="File exists and overwrite=False.").model_dump()
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
        return FileResult(path=str(p), status="ok", size_bytes=len(content.encode())).model_dump()
    except Exception as e:
        return FileResult(path=str(p), status="exception", message=str(e)).model_dump()


def list_directory(path: str, pattern: str = "*") -> dict:
    """List files and subdirectories at a given path.

    Args:
        path: Directory path to list.
        pattern: Glob pattern to filter entries (default '*').
    """
    p = Path(path).expanduser()
    if not p.exists():
        return {"status": "not_found", "path": str(p), "entries": []}
    if not p.is_dir():
        return {"status": "error", "path": str(p), "message": "Not a directory"}
    try:
        entries = [
            DirEntry(
                name=e.name,
                kind="dir" if e.is_dir() else "file",
                size_bytes=e.stat().st_size if e.is_file() else 0,
            ).model_dump()
            for e in sorted(p.glob(pattern))
        ]
        return {"status": "ok", "path": str(p), "count": len(entries), "entries": entries}
    except Exception as e:
        return {"status": "exception", "error": str(e), "entries": []}


def delete_file(path: str) -> dict:
    """Delete a file. Does not delete directories.

    Args:
        path: Absolute or relative path to the file.
    """
    p = Path(path).expanduser()
    if not p.exists():
        return {"status": "not_found", "path": str(p)}
    if not p.is_file():
        return {"status": "error", "message": "Path is not a file — use shell to remove directories."}
    try:
        p.unlink()
        return {"status": "deleted", "path": str(p)}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Code execution
# ---------------------------------------------------------------------------

def execute_python(code: str, timeout_secs: int = 30) -> dict:
    """Execute Python code in a subprocess and return stdout/stderr.

    Args:
        code: Python source code to execute.
        timeout_secs: Max execution time in seconds (default 30).
    """
    # Validate syntax before running
    try:
        ast.parse(code)
    except SyntaxError as e:
        return ExecResult(status="syntax_error", stderr=str(e)).model_dump()

    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True, timeout=timeout_secs,
        )
        return ExecResult(
            status="ok" if result.returncode == 0 else "error",
            stdout=result.stdout[-3000:],
            stderr=result.stderr[-2000:],
            returncode=result.returncode,
        ).model_dump()
    except subprocess.TimeoutExpired:
        return ExecResult(status="timeout", stderr=f"Timed out after {timeout_secs}s").model_dump()
    except Exception as e:
        return ExecResult(status="exception", stderr=str(e)).model_dump()


def run_shell(command: str, cwd: str = "", timeout_secs: int = 60) -> dict:
    """Run a shell command and return output.

    Args:
        command: Shell command string.
        cwd: Working directory (default: current dir).
        timeout_secs: Max execution time in seconds (default 60).
    """
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True,
            timeout=timeout_secs, cwd=cwd or None,
        )
        return ExecResult(
            status="ok" if result.returncode == 0 else "error",
            stdout=result.stdout[-3000:],
            stderr=result.stderr[-2000:],
            returncode=result.returncode,
        ).model_dump()
    except subprocess.TimeoutExpired:
        return ExecResult(status="timeout", stderr=f"Timed out after {timeout_secs}s").model_dump()
    except Exception as e:
        return ExecResult(status="exception", stderr=str(e)).model_dump()


# ---------------------------------------------------------------------------
# ADK tool bindings
# ---------------------------------------------------------------------------

register   = FunctionTool(func=register_tool)
audit      = FunctionTool(func=inspect_tools)
read       = FunctionTool(func=read_file)
write      = FunctionTool(func=write_file)
ls         = FunctionTool(func=list_directory)
rm         = FunctionTool(func=delete_file)
exec_py    = FunctionTool(func=execute_python)
shell      = FunctionTool(func=run_shell)
