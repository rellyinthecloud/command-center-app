from __future__ import annotations

import subprocess
import shutil
import json
import os
from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class ThreatEvent(BaseModel):
    timestamp: str
    agent_id: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    description: str
    target: str = ""
    action_taken: str = ""


class DeviceRecord(BaseModel):
    mac: str
    name: str = "Unknown"
    protocol: str  # wifi, ble, zigbee, ethernet
    rssi: int = 0
    first_seen: str
    last_seen: str
    risk_level: str = "UNKNOWN"
    tags: list[str] = Field(default_factory=list)


# In-memory state (persisted in ToolContext by the agent)
_threat_log: list[dict[str, Any]] = []
_device_inventory: dict[str, dict[str, Any]] = {}


def log_threat_event(
    agent_id: str,
    severity: str,
    description: str,
    target: str = "",
    action_taken: str = "",
) -> dict[str, str]:
    """Log a threat event to the Command Center threat log.

    Args:
        agent_id: ID of the agent reporting the threat.
        severity: Severity level: LOW, MEDIUM, HIGH, or CRITICAL.
        description: Human-readable description of the threat.
        target: MAC address, IP, or identifier of the threat source.
        action_taken: What action was taken in response (if any).

    Returns:
        dict with status and event_id.
    """
    event = ThreatEvent(
        timestamp=datetime.utcnow().isoformat(),
        agent_id=agent_id,
        severity=severity.upper(),
        description=description,
        target=target,
        action_taken=action_taken,
    )
    _threat_log.append(event.model_dump())
    return {"status": "logged", "event_id": f"evt_{len(_threat_log)}", "severity": severity.upper()}


def get_threat_log(limit: int = 20, min_severity: str = "LOW") -> dict[str, Any]:
    """Retrieve recent threat events from the log.

    Args:
        limit: Maximum number of events to return (default 20).
        min_severity: Minimum severity to include: LOW, MEDIUM, HIGH, CRITICAL.

    Returns:
        dict with events list and total count.
    """
    severity_rank = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}
    min_rank = severity_rank.get(min_severity.upper(), 0)
    filtered = [
        e for e in _threat_log
        if severity_rank.get(e.get("severity", "LOW"), 0) >= min_rank
    ]
    return {
        "total": len(filtered),
        "events": filtered[-limit:],
    }


def register_device(
    mac: str,
    protocol: str,
    name: str = "Unknown",
    rssi: int = 0,
    risk_level: str = "UNKNOWN",
    tags: str = "",
) -> dict[str, str]:
    """Register or update a device in the Command Center inventory.

    Args:
        mac: Device MAC address (unique identifier).
        protocol: Protocol type: wifi, ble, zigbee, or ethernet.
        name: Human-readable device name if known.
        rssi: Signal strength in dBm (negative integer).
        risk_level: Risk level: UNKNOWN, LOW, MEDIUM, HIGH, CRITICAL.
        tags: Comma-separated tags (e.g. "iot,camera,vulnerable").

    Returns:
        dict with status and mac.
    """
    now = datetime.utcnow().isoformat()
    existing = _device_inventory.get(mac, {})
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    record = DeviceRecord(
        mac=mac,
        name=name,
        protocol=protocol,
        rssi=rssi,
        first_seen=existing.get("first_seen", now),
        last_seen=now,
        risk_level=risk_level.upper(),
        tags=tag_list,
    )
    _device_inventory[mac] = record.model_dump()
    action = "updated" if existing else "registered"
    return {"status": action, "mac": mac, "risk_level": risk_level.upper()}


def get_device_inventory(protocol_filter: str = "") -> dict[str, Any]:
    """Get the full device inventory, optionally filtered by protocol.

    Args:
        protocol_filter: Filter by protocol (wifi, ble, zigbee, ethernet). Empty = all.

    Returns:
        dict with device list and counts by protocol.
    """
    devices = list(_device_inventory.values())
    if protocol_filter:
        devices = [d for d in devices if d.get("protocol") == protocol_filter.lower()]
    counts: dict[str, int] = {}
    for d in _device_inventory.values():
        p = d.get("protocol", "unknown")
        counts[p] = counts.get(p, 0) + 1
    return {
        "total": len(devices),
        "by_protocol": counts,
        "devices": devices,
    }


def get_system_status() -> dict[str, Any]:
    """Get overall system health: running processes, interfaces, disk usage.

    Returns:
        dict with system metrics and agent process info.
    """
    import psutil  # type: ignore[import]

    try:
        cpu = psutil.cpu_percent(interval=0.5)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        # Find any running ADK agent processes
        agent_procs = []
        for proc in psutil.process_iter(["pid", "name", "cmdline"]):
            try:
                cmdline = " ".join(proc.info.get("cmdline") or [])
                if "adk" in cmdline.lower() or "fast_api_app" in cmdline:
                    agent_procs.append({"pid": proc.info["pid"], "cmd": cmdline[:80]})
            except Exception:
                pass
        return {
            "cpu_percent": cpu,
            "memory_used_gb": round(mem.used / 1e9, 2),
            "memory_total_gb": round(mem.total / 1e9, 2),
            "disk_used_gb": round(disk.used / 1e9, 2),
            "disk_total_gb": round(disk.total / 1e9, 2),
            "agent_processes": agent_procs,
            "threat_log_size": len(_threat_log),
            "devices_tracked": len(_device_inventory),
        }
    except ImportError:
        return {"status": "error", "message": "psutil not installed. Run: pip install psutil"}
    except Exception as e:
        return {"status": "error", "error": str(e)}


def send_override_command(target_agent: str, command: str) -> dict[str, str]:
    """Send an immediate override command to a target agent.

    This is the human override mechanism. Use to STOP, PAUSE, or RESUME any agent.

    Args:
        target_agent: Agent name to send the command to (e.g. security_orchestrator).
        command: Command to send: STOP, PAUSE, RESUME, or STATUS.

    Returns:
        dict with status and acknowledgment.
    """
    valid_commands = {"STOP", "PAUSE", "RESUME", "STATUS"}
    if command.upper() not in valid_commands:
        return {"status": "error", "message": f"Invalid command. Valid: {valid_commands}"}
    log_threat_event(
        agent_id="command_center",
        severity="LOW",
        description=f"Human override: {command} sent to {target_agent}",
        action_taken=command,
    )
    return {
        "status": "sent",
        "target": target_agent,
        "command": command.upper(),
        "note": f"Override '{command}' dispatched to {target_agent}.",
    }
