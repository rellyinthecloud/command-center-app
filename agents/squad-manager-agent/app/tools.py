from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

EVENT_BRIDGE = "http://localhost:8002"

# In-memory squad registry (persists for agent lifetime)
_SQUADS: dict[str, dict[str, Any]] = {}


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class Squad(BaseModel):
    name: str
    agent_ids: list[str]
    mission: str = ""
    status: str = "idle"   # idle | active | recalled | error
    created_at: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"))
    dispatched_at: str = ""
    recalled_at: str = ""


class SquadCommand(BaseModel):
    squad_name: str
    agent_id: str
    prompt: str
    status: str = "sent"
    response: str = ""


class AgentHealth(BaseModel):
    agent_id: str
    name: str
    port: int
    model: str
    status: str
    last_checked: str


# ---------------------------------------------------------------------------
# Squad lifecycle management
# ---------------------------------------------------------------------------

def create_squad(name: str, agent_ids: list[str], mission: str = "") -> dict[str, Any]:
    """Define a new squad with a set of agents and an optional mission description.

    Args:
        name: Unique name for this squad (e.g. 'recon_squad', 'red_team_alpha').
        agent_ids: List of agent IDs to include (e.g. ['security_orchestrator', 'security_forensics']).
        mission: Optional description of this squad's mission objective.

    Returns:
        dict with the created squad definition and status.
    """
    if name in _SQUADS:
        return {"status": "exists", "message": f"Squad '{name}' already exists. Use a different name or recall it first.", "squad": _SQUADS[name]}

    squad = Squad(name=name, agent_ids=agent_ids, mission=mission)
    _SQUADS[name] = squad.model_dump()
    return {"status": "created", "squad": squad.model_dump()}


def dispatch_squad(squad_name: str, prompt: str) -> dict[str, Any]:
    """Dispatch a squad — send the given prompt to all agents in the squad via the event bridge.

    Args:
        squad_name: Name of the squad to dispatch.
        prompt: The mission prompt to send to all squad agents.

    Returns:
        dict with per-agent dispatch results and overall status.
    """
    if squad_name not in _SQUADS:
        return {"status": "error", "message": f"Squad '{squad_name}' not found. Create it first with create_squad()."}

    squad = _SQUADS[squad_name]
    squad["status"] = "active"
    squad["mission"] = prompt
    squad["dispatched_at"] = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    results: list[dict[str, Any]] = []
    for agent_id in squad["agent_ids"]:
        result = _run_agent(agent_id, prompt)
        cmd = SquadCommand(squad_name=squad_name, agent_id=agent_id, prompt=prompt, status=result.get("status", "unknown"), response=str(result.get("message", "")))
        results.append(cmd.model_dump())

    return {
        "status": "dispatched",
        "squad_name": squad_name,
        "agent_count": len(squad["agent_ids"]),
        "results": results,
        "timestamp": squad["dispatched_at"],
    }


def recall_squad(squad_name: str) -> dict[str, Any]:
    """Recall a squad — send a stop/status prompt to all squad agents.

    Args:
        squad_name: Name of the squad to recall.

    Returns:
        dict with recall status for each agent in the squad.
    """
    if squad_name not in _SQUADS:
        return {"status": "error", "message": f"Squad '{squad_name}' not found."}

    squad = _SQUADS[squad_name]
    squad["status"] = "recalled"
    squad["recalled_at"] = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    results: list[dict[str, Any]] = []
    for agent_id in squad["agent_ids"]:
        result = _run_agent(agent_id, "status")
        results.append({"agent_id": agent_id, "status": result.get("status", "unknown")})

    return {
        "status": "recalled",
        "squad_name": squad_name,
        "recalled_at": squad["recalled_at"],
        "agent_results": results,
    }


def list_squads() -> dict[str, Any]:
    """List all defined squads, their members, status, and mission descriptions.

    Returns:
        dict with all squads and their current state.
    """
    return {
        "status": "ok",
        "squad_count": len(_SQUADS),
        "squads": list(_SQUADS.values()),
    }


def disband_squad(squad_name: str) -> dict[str, Any]:
    """Disband and remove a squad from the registry.

    Args:
        squad_name: Name of the squad to disband.

    Returns:
        dict confirming removal.
    """
    if squad_name not in _SQUADS:
        return {"status": "error", "message": f"Squad '{squad_name}' not found."}
    removed = _SQUADS.pop(squad_name)
    return {"status": "disbanded", "squad": removed}


# ---------------------------------------------------------------------------
# Agent health checks
# ---------------------------------------------------------------------------

def get_agent_status(agent_id: str = "") -> dict[str, Any]:
    """Check the health status of one or all registered agents via the event bridge.

    Args:
        agent_id: Specific agent ID to check, or '' to check all agents (default '').

    Returns:
        dict with agent health status, ports, and models.
    """
    url = f"{EVENT_BRIDGE}/agents"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            agents: list[dict[str, Any]] = json.loads(resp.read())

        if agent_id:
            agents = [a for a in agents if a.get("agent_id") == agent_id]
            if not agents:
                return {"status": "not_found", "agent_id": agent_id}

        healthy = [a for a in agents if a.get("status") == "healthy"]
        return {
            "status": "ok",
            "total": len(agents),
            "healthy": len(healthy),
            "unreachable": len(agents) - len(healthy),
            "agents": agents,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run_agent(agent_id: str, prompt: str) -> dict[str, Any]:
    """Send a run command to a specific agent via the event bridge."""
    payload = json.dumps({"agent_id": agent_id, "prompt": prompt}).encode()
    try:
        req = urllib.request.Request(
            f"{EVENT_BRIDGE}/run",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return {"status": "http_error", "code": e.code, "message": str(e)}
    except Exception as e:
        return {"status": "exception", "message": str(e)}
