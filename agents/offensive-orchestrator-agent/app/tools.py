from __future__ import annotations
import json
import urllib.request
from datetime import datetime
from typing import Any

EVENT_BRIDGE = "http://localhost:8002"
_active_campaigns: list[dict] = []

def _now() -> str:
    return datetime.utcnow().isoformat() + "Z"

def plan_campaign(targets: str, techniques: str) -> dict[str, Any]:
    """Plan an authorized offensive security campaign.
    Args:
        targets: Comma-separated list of target MACs or IPs
        techniques: Comma-separated offensive techniques (e.g. deauth,probe,ble_scan)
    """
    target_list = [t.strip() for t in targets.split(",") if t.strip()]
    technique_list = [t.strip() for t in techniques.split(",") if t.strip()]
    campaign = {
        "id": f"campaign_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
        "targets": target_list,
        "techniques": technique_list,
        "status": "planned",
        "created_at": _now(),
        "phases": [
            {"phase": 1, "action": "reconnaissance", "techniques": [t for t in technique_list if t in ["probe", "ble_scan", "port_scan"]]},
            {"phase": 2, "action": "exploitation", "techniques": [t for t in technique_list if t in ["deauth", "rogue_ap", "credential_test"]]},
            {"phase": 3, "action": "reporting", "techniques": ["log_results"]},
        ],
    }
    _active_campaigns.append(campaign)
    return campaign

def dispatch_attacker(agent_id: str, target: str, command: str) -> dict[str, Any]:
    """Dispatch an offensive agent to attack a specific target.
    Args:
        agent_id: Agent to dispatch — ble_attacker | wifi_attacker | iot_exploiter
        target: Target MAC or IP address
        command: Command to send to the agent
    """
    agent_ports = {
        "ble_attacker": 18094,
        "wifi_attacker": 18095,
        "iot_exploiter": 18096,
    }
    port = agent_ports.get(agent_id)
    if not port:
        return {"error": f"unknown agent: {agent_id}", "valid_agents": list(agent_ports.keys())}
    payload = json.dumps({"agent_id": agent_id, "prompt": f"{command} {target}"}).encode()
    try:
        req = urllib.request.Request(
            f"{EVENT_BRIDGE}/run",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            return {"dispatched": True, "agent": agent_id, "target": target, "response": json.loads(r.read())}
    except Exception as e:
        return {"dispatched": False, "agent": agent_id, "target": target, "error": str(e)}

def monitor_campaign() -> dict[str, Any]:
    """Get the status of all active offensive campaigns.
    """
    if not _active_campaigns:
        return {"campaigns": [], "active_count": 0}
    return {
        "campaigns": _active_campaigns,
        "active_count": sum(1 for c in _active_campaigns if c.get("status") in ["planned", "running"]),
    }

def abort_campaign() -> dict[str, Any]:
    """Abort all active offensive campaigns immediately.
    """
    aborted = 0
    for c in _active_campaigns:
        if c.get("status") in ["planned", "running"]:
            c["status"] = "aborted"
            c["aborted_at"] = _now()
            aborted += 1
    payload = json.dumps({
        "agent_id": "offensive_orchestrator",
        "severity": "HIGH",
        "description": f"Offensive campaign ABORTED — {aborted} campaigns stopped by operator",
        "target": "all",
        "action_taken": "abort_all_campaigns",
    }).encode()
    try:
        req = urllib.request.Request(f"{EVENT_BRIDGE}/threat", data=payload, headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=5).close()
    except Exception:
        pass
    return {"aborted_campaigns": aborted, "status": "all_stopped", "timestamp": _now()}
