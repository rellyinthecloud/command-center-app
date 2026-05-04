from __future__ import annotations
import json
import shutil
import subprocess
import urllib.request
from datetime import datetime
from typing import Any

EVENT_BRIDGE = "http://localhost:8002"

def _now() -> str:
    return datetime.utcnow().isoformat() + "Z"

def _run(cmd: list[str], timeout: int = 15) -> tuple[str, str, int]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout, r.stderr, r.returncode
    except subprocess.TimeoutExpired:
        return "", "timeout", 124
    except FileNotFoundError:
        return "", f"not found: {cmd[0]}", 127

def deauth_device(mac: str, interface: str = "wlan0", count: int = 10) -> dict[str, Any]:
    """Send deauthentication frames to disconnect a WiFi device.
    Args:
        mac: Target device MAC address
        interface: Monitor mode interface (e.g. wlan0mon)
        count: Number of deauth packets to send
    """
    if not shutil.which("aireplay-ng"):
        return {"mac": mac, "error": "aireplay-ng not installed (aircrack-ng suite required)", "status": "failed"}
    _, stderr, rc = _run(["aireplay-ng", "--deauth", str(count), "-a", mac, interface])
    status = "sent" if rc == 0 else "failed"
    result = {"mac": mac, "interface": interface, "deauth_count": count, "status": status}
    if rc != 0:
        result["error"] = stderr[:200]
    _report_action(mac, f"deauth {count} frames sent", "MEDIUM")
    return result

def block_mac(mac: str) -> dict[str, Any]:
    """Block a device MAC address using iptables (requires root).
    Args:
        mac: Device MAC address to block
    """
    if not shutil.which("iptables"):
        return {"mac": mac, "error": "iptables not found", "status": "failed"}
    _, stderr, rc = _run(["iptables", "-I", "INPUT", "-m", "mac", "--mac-source", mac, "-j", "DROP"])
    if rc == 0:
        _report_action(mac, f"MAC {mac} blocked via iptables", "HIGH")
        return {"mac": mac, "status": "blocked", "rule": "INPUT DROP"}
    return {"mac": mac, "status": "failed", "error": stderr[:200]}

def unblock_mac(mac: str) -> dict[str, Any]:
    """Remove the iptables block for a MAC address.
    Args:
        mac: Device MAC address to unblock
    """
    if not shutil.which("iptables"):
        return {"mac": mac, "error": "iptables not found", "status": "failed"}
    _, stderr, rc = _run(["iptables", "-D", "INPUT", "-m", "mac", "--mac-source", mac, "-j", "DROP"])
    if rc == 0:
        return {"mac": mac, "status": "unblocked"}
    return {"mac": mac, "status": "failed", "error": stderr[:200]}

def list_blocked() -> dict[str, Any]:
    """List all currently blocked MAC addresses in iptables.
    """
    if not shutil.which("iptables"):
        return {"error": "iptables not found", "blocked": []}
    stdout, _, _ = _run(["iptables", "-L", "INPUT", "-v", "-n"])
    blocked = []
    for line in stdout.splitlines():
        if "mac" in line.lower() and "DROP" in line:
            import re
            m = re.search(r"([0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5})", line)
            if m:
                blocked.append(m.group(1))
    return {"blocked_macs": blocked, "count": len(blocked)}

def isolate_device(mac: str, interface: str = "wlan0") -> dict[str, Any]:
    """Full device isolation: deauth + MAC block combined.
    Args:
        mac: Device MAC address to isolate
        interface: WiFi interface for deauth
    """
    deauth_result = deauth_device(mac, interface, count=20)
    block_result = block_mac(mac)
    _report_action(mac, f"device {mac} fully isolated (deauth + iptables block)", "HIGH")
    return {
        "mac": mac,
        "isolation_status": "complete" if block_result.get("status") == "blocked" else "partial",
        "deauth": deauth_result,
        "block": block_result,
    }

def _report_action(mac: str, description: str, severity: str) -> None:
    payload = json.dumps({
        "agent_id": "neutralization",
        "severity": severity,
        "description": description,
        "target": mac,
        "action_taken": description,
    }).encode()
    try:
        req = urllib.request.Request(
            f"{EVENT_BRIDGE}/threat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=5).close()
    except Exception:
        pass
