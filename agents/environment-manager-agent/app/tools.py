from __future__ import annotations

import subprocess
import shutil
import sys
import os
import re
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class InterfaceInfo(BaseModel):
    name: str
    status: str
    mode: str = "Unknown"
    driver: str = "Unknown"


class PackageInfo(BaseModel):
    name: str
    version: str
    location: str = ""


class VenvInfo(BaseModel):
    name: str
    path: str
    python_version: str
    exists: bool


class DependencyCheck(BaseModel):
    command: str
    found: bool
    path: str = ""
    version: str = ""


class SecretResult(BaseModel):
    key: str
    status: str
    value: str = ""
    message: str = ""


# ---------------------------------------------------------------------------
# Wireless interface discovery
# ---------------------------------------------------------------------------

def list_wireless_interfaces() -> list[dict]:
    """List all wireless interfaces with status, mode, and driver info.

    Returns:
        List of interface dicts with name, status, mode, driver fields.
    """
    try:
        result = subprocess.run(
            ["ip", "-o", "link", "show"],
            capture_output=True, text=True
        )
        interfaces: list[InterfaceInfo] = []
        for line in result.stdout.splitlines():
            parts = line.split(": ")
            if len(parts) < 2:
                continue
            name = parts[1].strip().split("@")[0]
            if not any(prefix in name for prefix in ("wlan", "wlp", "wlx", "mon")):
                continue
            status = "up" if "UP" in line else "down"
            mode = "monitor" if "mon" in name else "managed"
            # Try to get driver from ethtool
            driver = "Unknown"
            ethtool_r = subprocess.run(
                ["ethtool", "-i", name],
                capture_output=True, text=True
            )
            for eline in ethtool_r.stdout.splitlines():
                if eline.startswith("driver:"):
                    driver = eline.split(":", 1)[1].strip()
                    break
            interfaces.append(InterfaceInfo(name=name, status=status, mode=mode, driver=driver))
        return [i.model_dump() for i in interfaces]
    except Exception as e:
        return [InterfaceInfo(name="error", status=str(e)).model_dump()]


# ---------------------------------------------------------------------------
# Dependency / command checks
# ---------------------------------------------------------------------------

def check_dependency(command: str) -> dict:
    """Check if a system command is installed, and get its version if possible.

    Args:
        command: Command name to check (e.g. airmon-ng, bettercap, kismet, nmap).

    Returns:
        dict with found (bool), path, and version string.
    """
    path = shutil.which(command)
    version = ""
    if path:
        # Try common version flags
        for flag in ("--version", "-version", "-V", "version"):
            try:
                r = subprocess.run(
                    [command, flag],
                    capture_output=True, text=True, timeout=5
                )
                out = (r.stdout + r.stderr).strip()
                if out:
                    version = out.splitlines()[0][:80]
                    break
            except Exception:
                continue
    return DependencyCheck(
        command=command,
        found=path is not None,
        path=path or "",
        version=version,
    ).model_dump()


def check_kernel_module(module: str) -> dict:
    """Check if a kernel module is currently loaded (useful for wireless drivers).

    Args:
        module: Module name to check (e.g. ath9k, mac80211_hwsim, btusb, iwlwifi).

    Returns:
        dict with module, loaded (bool), and details string.
    """
    try:
        r = subprocess.run(["lsmod"], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            if line.startswith(module + " ") or line.startswith(module + "\t"):
                parts = line.split()
                return {"module": module, "loaded": True, "size": parts[1] if len(parts) > 1 else "", "details": line}
        return {"module": module, "loaded": False, "details": "Not found in lsmod output"}
    except Exception as e:
        return {"module": module, "loaded": False, "details": str(e)}


def get_system_os() -> dict:
    """Return the local OS name, version, and architecture.

    Returns:
        dict with os_name, version, arch, kernel fields.
    """
    info: dict[str, str] = {}
    try:
        with open("/etc/os-release") as f:
            for line in f:
                line = line.strip()
                if "=" in line:
                    k, v = line.split("=", 1)
                    info[k] = v.strip('"')
    except Exception:
        pass
    import platform
    return {
        "os_name": info.get("NAME", platform.system()),
        "version": info.get("VERSION_ID", platform.release()),
        "pretty_name": info.get("PRETTY_NAME", ""),
        "arch": platform.machine(),
        "kernel": platform.release(),
        "python": sys.version.split()[0],
    }


# ---------------------------------------------------------------------------
# Package management
# ---------------------------------------------------------------------------

def pip_install(
    package: str,
    upgrade: bool = False,
    force_reinstall: bool = False,
    index_url: str = "",
) -> dict:
    """Install or upgrade a Python package using uv pip.

    Args:
        package: Package name with optional version spec (e.g. 'scapy>=2.5', 'btlejack').
        upgrade: If True, add --upgrade flag.
        force_reinstall: If True, add --force-reinstall flag.
        index_url: Optional custom PyPI index URL.

    Returns:
        dict with status, output, and returncode.
    """
    cmd = ["uv", "pip", "install"]
    if not shutil.which("uv"):
        # Fall back to pip
        cmd = [sys.executable, "-m", "pip", "install"]
    if upgrade:
        cmd.append("--upgrade")
    if force_reinstall:
        cmd.append("--force-reinstall")
    if index_url:
        cmd.extend(["--index-url", index_url])
    cmd.append(package)
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return {
            "status": "success" if result.returncode == 0 else "error",
            "package": package,
            "output": (result.stdout + result.stderr).strip()[-1500:],
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "package": package, "message": "pip install timed out after 120s"}
    except Exception as e:
        return {"status": "exception", "package": package, "error": str(e)}


def list_installed_packages(filter_name: str = "") -> dict:
    """List installed Python packages, optionally filtered by name substring.

    Args:
        filter_name: If set, only return packages whose name contains this string.

    Returns:
        dict with total count and packages list (name, version, location).
    """
    cmd = [sys.executable, "-m", "pip", "list", "--format=json"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        import json
        raw: list[dict] = json.loads(r.stdout)
        if filter_name:
            raw = [p for p in raw if filter_name.lower() in p["name"].lower()]
        packages = [
            PackageInfo(name=p["name"], version=p["version"]).model_dump()
            for p in raw
        ]
        return {"total": len(packages), "packages": packages}
    except Exception as e:
        return {"status": "error", "error": str(e), "packages": []}


def generate_requirements(output_path: str = "requirements.txt") -> dict:
    """Generate a requirements.txt from the current Python environment.

    Args:
        output_path: File path to write requirements.txt (default: requirements.txt).

    Returns:
        dict with status, path, and package count.
    """
    cmd = [sys.executable, "-m", "pip", "freeze"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        lines = [l for l in r.stdout.splitlines() if l.strip() and not l.startswith("-e")]
        Path(output_path).write_text("\n".join(lines) + "\n")
        return {"status": "success", "path": output_path, "package_count": len(lines)}
    except Exception as e:
        return {"status": "error", "error": str(e)}


# ---------------------------------------------------------------------------
# Virtual environment management
# ---------------------------------------------------------------------------

def manage_venv(name: str, action: str = "create", base_dir: str = "/tmp/venvs") -> dict:
    """Create, delete, list, or inspect a local virtual environment.

    Args:
        name: Name of the virtual environment (ignored for action='list').
        action: One of: create, delete, info, list.
        base_dir: Base directory where venvs are stored (default: /tmp/venvs).

    Returns:
        dict with status and relevant info.
    """
    base = Path(base_dir)
    venv_path = base / name

    try:
        if action == "list":
            base.mkdir(parents=True, exist_ok=True)
            envs = [
                VenvInfo(
                    name=d.name,
                    path=str(d),
                    python_version=_venv_python_version(d),
                    exists=True,
                ).model_dump()
                for d in base.iterdir() if d.is_dir() and (d / "bin" / "python").exists()
            ]
            return {"status": "ok", "venvs": envs, "count": len(envs)}

        elif action == "create":
            base.mkdir(parents=True, exist_ok=True)
            if venv_path.exists():
                return {"status": "exists", "path": str(venv_path), "message": f"Venv '{name}' already exists."}
            subprocess.run([sys.executable, "-m", "venv", str(venv_path)], check=True, timeout=60)
            return {"status": "success", "path": str(venv_path), "message": f"Venv '{name}' created at {venv_path}."}

        elif action == "delete":
            if not venv_path.exists():
                return {"status": "not_found", "name": name}
            import shutil as _shutil
            _shutil.rmtree(venv_path)
            return {"status": "deleted", "name": name, "path": str(venv_path)}

        elif action == "info":
            if not venv_path.exists():
                return {"status": "not_found", "name": name}
            return VenvInfo(
                name=name,
                path=str(venv_path),
                python_version=_venv_python_version(venv_path),
                exists=True,
            ).model_dump()

        else:
            return {"status": "error", "message": f"Unknown action '{action}'. Valid: create, delete, info, list"}

    except subprocess.CalledProcessError as e:
        return {"status": "error", "message": str(e)}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


def _venv_python_version(venv_path: Path) -> str:
    py = venv_path / "bin" / "python"
    if not py.exists():
        return "Unknown"
    try:
        r = subprocess.run([str(py), "--version"], capture_output=True, text=True, timeout=5)
        return r.stdout.strip() or r.stderr.strip()
    except Exception:
        return "Unknown"


# ---------------------------------------------------------------------------
# Secrets / environment variable management
# ---------------------------------------------------------------------------

def manage_secret(key: str, value: Optional[str] = None, action: str = "get", env_file: str = ".env") -> dict:
    """Manage local secrets in a .env file.

    Args:
        key: Environment variable key name (e.g. WIFI_PASS, API_KEY).
        value: Value to set (required for action='set').
        action: One of: get, set, delete, list.
        env_file: Path to the .env file (default: .env).

    Returns:
        dict with status and value/message.
    """
    env_path = Path(env_file)

    try:
        if action == "get":
            # Load from .env then fall back to process env
            pairs = _parse_env_file(env_path)
            val = pairs.get(key) or os.getenv(key)
            if val is None:
                return SecretResult(key=key, status="not_found", message=f"'{key}' not found in {env_file} or environment.").model_dump()
            return SecretResult(key=key, status="found", value=val).model_dump()

        elif action == "set":
            if value is None:
                return SecretResult(key=key, status="error", message="value is required for action='set'").model_dump()
            pairs = _parse_env_file(env_path)
            pairs[key] = value
            _write_env_file(env_path, pairs)
            return SecretResult(key=key, status="set", message=f"'{key}' written to {env_file}.").model_dump()

        elif action == "delete":
            pairs = _parse_env_file(env_path)
            if key not in pairs:
                return SecretResult(key=key, status="not_found").model_dump()
            del pairs[key]
            _write_env_file(env_path, pairs)
            return SecretResult(key=key, status="deleted", message=f"'{key}' removed from {env_file}.").model_dump()

        elif action == "list":
            pairs = _parse_env_file(env_path)
            # Return keys only — never expose values
            return {"status": "ok", "file": env_file, "keys": list(pairs.keys()), "count": len(pairs)}

        else:
            return {"status": "error", "message": f"Unknown action '{action}'. Valid: get, set, delete, list"}

    except Exception as e:
        return {"status": "exception", "error": str(e)}


def _parse_env_file(path: Path) -> dict[str, str]:
    pairs: dict[str, str] = {}
    if not path.exists():
        return pairs
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            pairs[k.strip()] = v.strip().strip('"').strip("'")
    return pairs


def _write_env_file(path: Path, pairs: dict[str, str]) -> None:
    path.write_text("\n".join(f'{k}="{v}"' for k, v in pairs.items()) + "\n")


# ---------------------------------------------------------------------------
# File system access
# ---------------------------------------------------------------------------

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


def read_file(path: str, max_bytes: int = 50000) -> dict:
    """Read a text file from the filesystem.

    Args:
        path: Absolute or relative file path (~ expanded).
        max_bytes: Maximum bytes to return (default 50000).
    """
    p = Path(path).expanduser()
    if not p.exists():
        return FileResult(path=str(p), status="not_found").model_dump()
    if not p.is_file():
        return FileResult(path=str(p), status="error", message="Not a file").model_dump()
    try:
        content = p.read_bytes()[:max_bytes].decode("utf-8", errors="replace")
        return FileResult(path=str(p), status="ok", content=content, size_bytes=p.stat().st_size).model_dump()
    except Exception as e:
        return FileResult(path=str(p), status="exception", message=str(e)).model_dump()


def write_file(path: str, content: str, overwrite: bool = True) -> dict:
    """Write content to a file, creating parent directories as needed.

    Args:
        path: Absolute or relative file path.
        content: Text content to write.
        overwrite: If False, refuse to overwrite an existing file.
    """
    p = Path(path).expanduser()
    if p.exists() and not overwrite:
        return FileResult(path=str(p), status="refused", message="File exists and overwrite=False").model_dump()
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
        return FileResult(path=str(p), status="ok", size_bytes=len(content.encode())).model_dump()
    except Exception as e:
        return FileResult(path=str(p), status="exception", message=str(e)).model_dump()


def list_directory(path: str, pattern: str = "*") -> dict:
    """List files and subdirectories at a path.

    Args:
        path: Directory path to list.
        pattern: Glob pattern to filter (default '*').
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
