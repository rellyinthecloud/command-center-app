#!/usr/bin/env python3
"""
Tandemwork Event Bridge — central data aggregator for all agents.
Serves port 8002. Provides health, devices, threats, logs, and SSE stream.
"""
from __future__ import annotations

import ast
import asyncio
import json
import os
import signal
import sqlite3
import subprocess
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, AsyncGenerator, Optional

import aiohttp
from native_scan import run_ble_scan as _native_ble, run_wifi_scan as _native_wifi
import psutil
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

# Resolve paths relative to this file's location (bridge/ is inside command-center-app/)
_HERE = Path(__file__).parent  # .../command-center-app/bridge/
_PROJECT = _HERE.parent        # .../command-center-app/

DB_PATH = _PROJECT / "data" / "tandemwork.db"

AGENTS: dict[str, dict] = {
    "tooling":               {"name": "ToolingAgent",             "port": 18081, "model": "nemotron-3-nano:4b"},
    "environment_manager":   {"name": "EnvironmentManagerAgent",  "port": 18082, "model": "rnj-1:8b"},
    "command_center":        {"name": "CommandCenterAgent",       "port": 18083, "model": "rnj-1:8b"},
    "security_orchestrator": {"name": "SecurityOrchestrator",    "port": 18084, "model": "rnj-1:8b"},
    "security_forensics":    {"name": "SecurityForensicsAgent",   "port": 18085, "model": "rnj-1:8b"},
    "wireless_discovery":    {"name": "WirelessDiscoveryAgent",   "port": 18086, "model": "rnj-1:8b"},
    "offensive_scan_detector": {"name": "OffensiveScanDetectorAgent", "port": 18087, "model": "rnj-1:8b"},
    "squad_manager":         {"name": "SquadManagerAgent",        "port": 18088, "model": "rnj-1:8b"},
    "fingerprinting":        {"name": "BLEIoTFingerprintingAgent","port": 18089, "model": "rnj-1:8b"},
    "vuln_assessment":       {"name": "VulnerabilityAssessmentAgent", "port": 18090, "model": "rnj-1:8b"},
    "traffic_analysis":      {"name": "TrafficAnomalyDetectionAgent", "port": 18091, "model": "rnj-1:8b"},
    "neutralization":        {"name": "ThreatNeutralizationAgent","port": 18092, "model": "rnj-1:8b"},
    "offensive_orchestrator": {"name": "RedTeamOrchestrator",    "port": 18093, "model": "rnj-1:8b"},
    "ble_attacker":          {"name": "BLEOffensiveAgent",        "port": 18094, "model": "rnj-1:8b"},
    "wifi_attacker":         {"name": "WiFiOffensiveAgent",       "port": 18095, "model": "rnj-1:8b"},
    "iot_exploiter":         {"name": "IoTExploitationAgent",     "port": 18096, "model": "rnj-1:8b"},
    "data_viz":              {"name": "DataVizAgent",             "port": 18097, "model": "rnj-1:8b"},
}

# Agent dir overrides (default: {id.replace('_','-')}-agent)
_AGENT_DIR_MAP: dict[str, str] = {
    "security_orchestrator":  "security-orchestrator",
    "security_forensics":     "forensics-agent",
    "wireless_discovery":     "discovery-agent",
    "offensive_scan_detector": "scan-detector-agent",
    "squad_manager":          "squad-manager-agent",
    "command_center":         "command-center-agent",
    "data_viz":               "data-viz-agent",
}

def _agent_dir(agent_id: str) -> Path:
    name = _AGENT_DIR_MAP.get(agent_id, agent_id.replace("_", "-") + "-agent")
    return _PROJECT / "agents" / name


# Agent group metadata — the only thing that stays in bridge config
AGENT_GROUPS: dict[str, dict] = {
    "security_orchestrator":  {"group": "core",      "color": "#00ff9d"},
    "command_center":         {"group": "core",      "color": "#00ff9d"},
    "squad_manager":          {"group": "core",      "color": "#00ff9d"},
    "environment_manager":    {"group": "core",      "color": "#00ff9d"},
    "tooling":                {"group": "core",      "color": "#00ff9d"},
    "wireless_discovery":     {"group": "recon",     "color": "#7c6fef"},
    "fingerprinting":         {"group": "recon",     "color": "#7c6fef"},
    "offensive_scan_detector":{"group": "recon",     "color": "#7c6fef"},
    "traffic_analysis":       {"group": "recon",     "color": "#7c6fef"},
    "security_forensics":     {"group": "analysis",  "color": "#ffa726"},
    "vuln_assessment":        {"group": "analysis",  "color": "#ffa726"},
    "data_viz":               {"group": "analysis",  "color": "#ffa726"},
    "neutralization":         {"group": "defense",   "color": "#00c853"},
    "offensive_orchestrator": {"group": "offensive", "color": "#f44336"},
    "ble_attacker":           {"group": "offensive", "color": "#f44336"},
    "wifi_attacker":          {"group": "offensive", "color": "#f44336"},
    "iot_exploiter":          {"group": "offensive", "color": "#f44336"},
}

_CHAIN_REGISTRY: Path = _PROJECT / "data" / "chains.json"

# Tool schema cache — keyed by agent_id, stores (mtime, schemas)
_tool_schema_cache: dict[str, tuple[float, list[dict]]] = {}


def _load_chains() -> list[dict]:
    if _CHAIN_REGISTRY.exists():
        try:
            return json.loads(_CHAIN_REGISTRY.read_text())
        except Exception:
            pass
    return []


def _save_chain(chain: dict) -> None:
    chains = _load_chains()
    chains.append(chain)
    _CHAIN_REGISTRY.write_text(json.dumps(chains[-500:], indent=2))


# ---------------------------------------------------------------------------
# Tool schema introspection — AST parsing of tools.py (no code execution)
# ---------------------------------------------------------------------------

def _ast_node_to_value(node: ast.expr) -> Any:
    """Convert an AST literal node to a Python value. No code is executed."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        v = _ast_node_to_value(node.operand)
        return -v if isinstance(v, (int, float)) else None
    if isinstance(node, ast.List):
        return [_ast_node_to_value(e) for e in node.elts]
    if isinstance(node, ast.Tuple):
        return tuple(_ast_node_to_value(e) for e in node.elts)
    if isinstance(node, ast.Dict):
        return {_ast_node_to_value(k): _ast_node_to_value(v) for k, v in zip(node.keys, node.values) if k}
    return None


def _py_type_label(node: ast.expr | None) -> str:
    if node is None:
        return "str"
    try:
        return ast.unparse(node)
    except Exception:
        return "str"


_KNOWN_ENUMS: dict[str, list[str]] = {
    "nmap_profile":     ["quick", "stealth", "service", "vuln", "full", "udp", "iot"],
    "profile":          ["quick", "stealth", "service", "vuln", "full", "udp", "iot"],
    "bettercap_preset": ["net", "arp", "wifi", "ble", "recon"],
    "preset":           ["net", "arp", "wifi", "ble", "recon"],
    "protocol":         ["wifi", "ble", "ethernet", "ssh", "telnet", "http", "ftp", "mqtt"],
    "action":           ["enable", "disable", "start", "stop"],
    "severity":         ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
    "min_severity":     ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
    "format":           ["txt", "json", "csv"],
    "band":             ["bg", "a", "abg"],
}


def _ui_type(name: str, type_label: str) -> str:
    if type_label == "bool":
        return "checkbox"
    if type_label.startswith(("int", "float")):
        return "number"
    if "Literal[" in type_label:
        return "select"
    if name in ("interface",):
        return "interface_select"
    if name in ("mac", "target_mac", "client_mac", "bssid"):
        return "mac_select"
    if name in _KNOWN_ENUMS:
        return "select"
    return "text"


def _literal_options(type_label: str) -> list[str]:
    import re
    m = re.search(r"Literal\[(.+)\]", type_label)
    if not m:
        return []
    return [v.strip().strip("'\"") for v in m.group(1).split(",")]


def _parse_tools_py(agent_id: str) -> list[dict[str, Any]]:
    """Parse an agent's tools.py via AST and return tool schemas. No code executed.
    Results cached by file mtime — re-parsed only when tools.py changes."""
    tools_path = _agent_dir(agent_id) / "app" / "tools.py"
    if not tools_path.exists():
        return []
    try:
        mtime = tools_path.stat().st_mtime
    except OSError:
        return []
    cached = _tool_schema_cache.get(agent_id)
    if cached and cached[0] == mtime:
        return cached[1]
    try:
        tree = ast.parse(tools_path.read_text())
    except SyntaxError:
        return []

    schemas: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
            continue

        docstring = ast.get_docstring(node) or ""
        all_args = [a for a in node.args.args if a.arg not in ("self", "tool_context", "ctx")]
        if not all_args and not docstring:
            continue

        n_no_default = len(all_args) - len(node.args.defaults)
        params: list[dict[str, Any]] = []

        for i, arg in enumerate(all_args):
            tlabel = _py_type_label(arg.annotation)
            uit = _ui_type(arg.arg, tlabel)
            param: dict[str, Any] = {
                "name": arg.arg,
                "type": tlabel,
                "ui_type": uit,
                "required": True,
                "options": [],
                "default": None,
            }
            di = i - n_no_default
            if 0 <= di < len(node.args.defaults):
                param["required"] = False
                param["default"] = _ast_node_to_value(node.args.defaults[di])

            if uit == "select":
                param["options"] = _literal_options(tlabel) or _KNOWN_ENUMS.get(arg.arg, [])
            elif arg.arg in _KNOWN_ENUMS:
                param["ui_type"] = "select"
                param["options"] = _KNOWN_ENUMS[arg.arg]

            params.append(param)

        tmpl = node.name + "".join(f" {p['name']}={{{p['name']}}}" for p in params)
        schemas.append({
            "name": node.name,
            "description": docstring.split("\n")[0] if docstring else "",
            "full_doc": docstring,
            "parameters": params,
            "prompt_template": tmpl,
        })

    _tool_schema_cache[agent_id] = (mtime, schemas)
    return schemas


# SSE subscribers — one queue per connected client
_sse_queues: list[asyncio.Queue] = []

# Tracked agent processes (for start/stop)
_agent_processes: dict[str, subprocess.Popen] = {}

# Active scan tracker — keyed by scan_id
_active_scans: dict[str, dict] = {}


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class AgentInfo(BaseModel):
    agent_id: str
    name: str
    port: int
    model: str
    status: str = "unknown"      # healthy | unreachable | error
    last_checked: str = ""
    running: bool = False        # True if managed process is alive


class SystemStatus(BaseModel):
    cpu_percent: float
    memory_used_gb: float
    memory_total_gb: float
    disk_used_gb: float
    disk_total_gb: float
    uptime_secs: float
    agents_healthy: int
    agents_total: int
    threat_count: int
    device_count: int
    timestamp: str


class ThreatEvent(BaseModel):
    id: Optional[int] = None
    timestamp: str = Field(default_factory=lambda: _now())
    agent_id: str
    severity: str                # LOW | MEDIUM | HIGH | CRITICAL
    description: str
    target: str = ""
    action_taken: str = ""
    acknowledged: bool = False


class ThreatAckResponse(BaseModel):
    id: int
    acknowledged: bool


class DeviceRecord(BaseModel):
    mac: str
    name: str = "Unknown"
    protocol: str                # wifi | ble | ethernet | zigbee
    rssi: int = 0
    manufacturer: str = ""
    risk_level: str = "UNKNOWN"  # UNKNOWN | LOW | MEDIUM | HIGH | CRITICAL
    first_seen: str = Field(default_factory=lambda: _now())
    last_seen: str = Field(default_factory=lambda: _now())
    lat: float = 0.0
    lng: float = 0.0
    tags: list[str] = Field(default_factory=list)
    trusted: bool = False


class ScanLogLine(BaseModel):
    id: Optional[int] = None
    timestamp: str = Field(default_factory=lambda: _now())
    agent_id: str
    message: str
    level: str = "info"          # info | warn | error


class RunRequest(BaseModel):
    agent_id: str
    prompt: str


class RunResponse(BaseModel):
    status: str
    agent_id: str
    pid: Optional[int] = None
    message: str = ""


class SSEEvent(BaseModel):
    event: str
    data: dict


class AgentControlResponse(BaseModel):
    agent_id: str
    action: str           # start | stop
    status: str           # ok | error
    message: str = ""
    running: bool = False


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=10000")
    return conn


def _init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS threat_events (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp    TEXT NOT NULL,
            agent_id     TEXT NOT NULL,
            severity     TEXT NOT NULL,
            description  TEXT NOT NULL,
            target       TEXT DEFAULT '',
            action_taken TEXT DEFAULT '',
            acknowledged INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS devices (
            mac          TEXT PRIMARY KEY,
            name         TEXT DEFAULT 'Unknown',
            protocol     TEXT NOT NULL,
            rssi         INTEGER DEFAULT 0,
            manufacturer TEXT DEFAULT '',
            risk_level   TEXT DEFAULT 'UNKNOWN',
            first_seen   TEXT NOT NULL,
            last_seen    TEXT NOT NULL,
            lat          REAL DEFAULT 0.0,
            lng          REAL DEFAULT 0.0,
            tags         TEXT DEFAULT '[]',
            trusted      INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS scan_logs (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            agent_id  TEXT NOT NULL,
            message   TEXT NOT NULL,
            level     TEXT DEFAULT 'info'
        );

        CREATE TABLE IF NOT EXISTS agent_status (
            agent_id     TEXT PRIMARY KEY,
            name         TEXT NOT NULL,
            port         INTEGER NOT NULL,
            model        TEXT NOT NULL,
            status       TEXT DEFAULT 'unknown',
            last_checked TEXT DEFAULT ''
        );
        """)
        # Migration: add acknowledged column if missing (idempotent)
        try:
            conn.execute("ALTER TABLE threat_events ADD COLUMN acknowledged INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass  # column already exists
        for agent_id, info in AGENTS.items():
            conn.execute("""
                INSERT OR IGNORE INTO agent_status (agent_id, name, port, model)
                VALUES (?, ?, ?, ?)
            """, (agent_id, info["name"], info["port"], info["model"]))
        conn.commit()


async def _push_sse(event: str, data: dict) -> None:
    payload = {"event": event, "data": data}
    dead = []
    for q in _sse_queues:
        try:
            q.put_nowait(payload)
        except asyncio.QueueFull:
            dead.append(q)
    for d in dead:
        _sse_queues.remove(d)


def _fetch_device(mac: str) -> Optional[DeviceRecord]:
    with _db() as conn:
        row = conn.execute("SELECT * FROM devices WHERE mac=?", (mac,)).fetchone()
    if not row:
        return None
    return DeviceRecord(
        **{k: v for k, v in dict(row).items() if k not in ("tags", "trusted")},
        tags=json.loads(row["tags"] or "[]"),
        trusted=bool(row["trusted"]),
    )


# ---------------------------------------------------------------------------
# Background health poller
# ---------------------------------------------------------------------------

_agent_cache: dict[str, AgentInfo] = {}


def _build_adk_cmd(agent_dir: Path, port: int) -> list[str]:
    """Return the command to start an ADK api_server for an agent.
    Prefers the shared workspace venv, then the agent-local venv, then uv run."""
    shared_adk = _PROJECT / ".venv" / "bin" / "adk"
    if shared_adk.exists():
        return [str(shared_adk), "api_server", "--host", "127.0.0.1", "--port", str(port), "."]
    local_adk = agent_dir / ".venv" / "bin" / "adk"
    if local_adk.exists():
        return [str(local_adk), "api_server", "--host", "127.0.0.1", "--port", str(port), "."]
    return ["uv", "run", "adk", "api_server", "--host", "127.0.0.1", "--port", str(port), "."]


async def _ensure_agent_running(agent_id: str) -> bool:
    """Start the agent if not already running. Returns True if started or already running."""
    proc = _agent_processes.get(agent_id)
    if proc is not None and proc.poll() is None:
        return True
    info = AGENTS.get(agent_id)
    if not info:
        return False
    agent_dir = _agent_dir(agent_id)
    if not agent_dir.exists():
        return False
    try:
        cmd = _build_adk_cmd(agent_dir, info["port"])
        proc = subprocess.Popen(cmd, cwd=str(agent_dir),
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        _agent_processes[agent_id] = proc
        asyncio.create_task(_stream_proc_output(proc, agent_id, is_run_output=False))
        await ingest_log(ScanLogLine(
            agent_id=agent_id,
            message=f"Auto-starting agent on port {info['port']} (pid={proc.pid})",
            level="info",
        ))
        cached = _agent_cache.get(agent_id)
        if cached:
            updated = cached.model_copy(update={"running": True})
            _agent_cache[agent_id] = updated
            await _push_sse("agent_status", updated.model_dump())
        return True
    except Exception:
        return False


async def _poll_agents() -> None:
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=3)) as session:
        while True:
            for agent_id, info in AGENTS.items():
                url = f"http://localhost:{info['port']}/health"
                agent_dir = _agent_dir(agent_id)
                configured = agent_dir.exists()
                status = "unreachable" if not configured else "configured"
                try:
                    async with session.get(url) as resp:
                        status = "healthy" if resp.status == 200 else "error"
                except Exception:
                    pass

                # Check if our managed process is still alive
                proc = _agent_processes.get(agent_id)
                running = proc is not None and proc.poll() is None

                checked = _now()
                agent_info = AgentInfo(
                    agent_id=agent_id,
                    name=info["name"],
                    port=info["port"],
                    model=info["model"],
                    status=status,
                    last_checked=checked,
                    running=running,
                )
                _agent_cache[agent_id] = agent_info

                with _db() as conn:
                    conn.execute("""
                        UPDATE agent_status SET status=?, last_checked=? WHERE agent_id=?
                    """, (status, checked, agent_id))
                    conn.commit()

                await _push_sse("agent_status", agent_info.model_dump())

            await asyncio.sleep(5)


# ---------------------------------------------------------------------------
# App lifecycle
# ---------------------------------------------------------------------------

async def _startup_all_agents() -> None:
    """Start every configured agent at launch with a 1-second stagger.
    Agents whose directory doesn't exist are skipped silently."""
    for agent_id in AGENTS:
        await _ensure_agent_running(agent_id)
        await asyncio.sleep(1.0)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    _init_db()
    for agent_id, info in AGENTS.items():
        _agent_cache[agent_id] = AgentInfo(
            agent_id=agent_id,
            name=info["name"],
            port=info["port"],
            model=info["model"],
        )
    poll_task = asyncio.create_task(_poll_agents())
    asyncio.create_task(_startup_all_agents())
    yield
    poll_task.cancel()
    for proc in _agent_processes.values():
        try:
            proc.terminate()
        except Exception:
            pass


app = FastAPI(title="Tandemwork Event Bridge", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "event_bridge", "port": 8002}


@app.get("/status", response_model=SystemStatus)
def get_status() -> SystemStatus:
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    boot = psutil.boot_time()

    healthy = sum(1 for a in _agent_cache.values() if a.status == "healthy")

    with _db() as conn:
        threats = conn.execute("SELECT COUNT(*) FROM threat_events").fetchone()[0]
        devices = conn.execute("SELECT COUNT(*) FROM devices").fetchone()[0]

    return SystemStatus(
        cpu_percent=psutil.cpu_percent(interval=0.1),
        memory_used_gb=round(mem.used / 1e9, 2),
        memory_total_gb=round(mem.total / 1e9, 2),
        disk_used_gb=round(disk.used / 1e9, 2),
        disk_total_gb=round(disk.total / 1e9, 2),
        uptime_secs=round(time.time() - boot, 0),
        agents_healthy=healthy,
        agents_total=len(AGENTS),
        threat_count=threats,
        device_count=devices,
        timestamp=_now(),
    )


@app.get("/agents", response_model=list[AgentInfo])
def get_agents() -> list[AgentInfo]:
    return list(_agent_cache.values())


@app.post("/agents/{agent_id}/start", response_model=AgentControlResponse)
async def start_agent(agent_id: str) -> AgentControlResponse:
    if agent_id not in AGENTS:
        raise HTTPException(status_code=404, detail=f"Unknown agent: {agent_id}")

    # Already running
    proc = _agent_processes.get(agent_id)
    if proc is not None and proc.poll() is None:
        return AgentControlResponse(
            agent_id=agent_id, action="start", status="ok",
            message="Already running", running=True,
        )

    info = AGENTS[agent_id]
    agent_dir = _agent_dir(agent_id)

    if not agent_dir.exists():
        return AgentControlResponse(
            agent_id=agent_id, action="start", status="error",
            message=f"Agent directory not found: {agent_dir}", running=False,
        )

    try:
        cmd = _build_adk_cmd(agent_dir, info["port"])
        proc = subprocess.Popen(
            cmd,
            cwd=str(agent_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        _agent_processes[agent_id] = proc

        # Stream startup output in background
        asyncio.create_task(_stream_proc_output(proc, agent_id, is_run_output=False))

        await ingest_log(ScanLogLine(
            agent_id=agent_id,
            message=f"Starting agent on port {info['port']} (pid={proc.pid})",
            level="info",
        ))

        # Update cache immediately
        cached = _agent_cache.get(agent_id)
        if cached:
            updated = cached.model_copy(update={"running": True})
            _agent_cache[agent_id] = updated
            await _push_sse("agent_status", updated.model_dump())

        return AgentControlResponse(
            agent_id=agent_id, action="start", status="ok",
            message=f"Agent started (pid={proc.pid})", running=True,
        )
    except Exception as e:
        return AgentControlResponse(
            agent_id=agent_id, action="start", status="error",
            message=str(e), running=False,
        )


@app.post("/agents/{agent_id}/stop", response_model=AgentControlResponse)
async def stop_agent(agent_id: str) -> AgentControlResponse:
    if agent_id not in AGENTS:
        raise HTTPException(status_code=404, detail=f"Unknown agent: {agent_id}")

    proc = _agent_processes.pop(agent_id, None)
    if proc is None or proc.poll() is not None:
        return AgentControlResponse(
            agent_id=agent_id, action="stop", status="ok",
            message="Agent was not running", running=False,
        )

    try:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

        await ingest_log(ScanLogLine(
            agent_id=agent_id,
            message=f"Agent stopped (exit code {proc.returncode})",
            level="info",
        ))

        cached = _agent_cache.get(agent_id)
        if cached:
            updated = cached.model_copy(update={"running": False, "status": "unreachable"})
            _agent_cache[agent_id] = updated
            await _push_sse("agent_status", updated.model_dump())

        return AgentControlResponse(
            agent_id=agent_id, action="stop", status="ok",
            message="Agent stopped", running=False,
        )
    except Exception as e:
        return AgentControlResponse(
            agent_id=agent_id, action="stop", status="error",
            message=str(e), running=False,
        )


@app.get("/threats", response_model=list[ThreatEvent])
def get_threats(
    limit: int = Query(default=50, le=500),
    min_severity: str = Query(default="LOW"),
    include_acked: bool = Query(default=False),
) -> list[ThreatEvent]:
    rank = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}
    min_rank = rank.get(min_severity.upper(), 0)
    ack_clause = "" if include_acked else "AND (acknowledged IS NULL OR acknowledged=0)"
    with _db() as conn:
        rows = conn.execute(f"""
            SELECT * FROM threat_events
            WHERE 1=1 {ack_clause}
            ORDER BY id DESC LIMIT ?
        """, (limit * 4,)).fetchall()
    events = [
        ThreatEvent(**{**dict(r), "acknowledged": bool(r["acknowledged"])})
        for r in rows
        if rank.get(r["severity"], 0) >= min_rank
    ]
    return events[:limit]


@app.post("/threats/{threat_id}/ack", response_model=ThreatAckResponse)
async def ack_threat(threat_id: int) -> ThreatAckResponse:
    with _db() as conn:
        row = conn.execute("SELECT id, acknowledged FROM threat_events WHERE id=?", (threat_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Threat not found")
        new_ack = 0 if row["acknowledged"] else 1
        conn.execute("UPDATE threat_events SET acknowledged=? WHERE id=?", (new_ack, threat_id))
        conn.commit()
    await _push_sse("threat", {"action": "ack", "id": threat_id, "acknowledged": bool(new_ack)})
    return ThreatAckResponse(id=threat_id, acknowledged=bool(new_ack))


@app.delete("/threats/clear")
async def clear_threats(acked_only: bool = Query(default=True)) -> dict:
    with _db() as conn:
        if acked_only:
            result = conn.execute("DELETE FROM threat_events WHERE acknowledged=1")
        else:
            result = conn.execute("DELETE FROM threat_events")
        deleted = result.rowcount
        conn.commit()
    await _push_sse("threat", {"action": "cleared", "count": deleted})
    return {"status": "ok", "deleted": deleted}


@app.get("/devices", response_model=list[DeviceRecord])
def get_devices(protocol: str = Query(default="")) -> list[DeviceRecord]:
    query = "SELECT * FROM devices"
    params: tuple = ()
    if protocol:
        query += " WHERE protocol=?"
        params = (protocol.lower(),)
    query += " ORDER BY trusted ASC, CASE risk_level WHEN 'CRITICAL' THEN 0 WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 WHEN 'LOW' THEN 3 ELSE 4 END ASC"
    with _db() as conn:
        rows = conn.execute(query, params).fetchall()
    return [
        DeviceRecord(
            **{k: v for k, v in dict(r).items() if k not in ("tags", "trusted")},
            tags=json.loads(r["tags"] or "[]"),
            trusted=bool(r["trusted"]),
        )
        for r in rows
    ]


@app.get("/logs", response_model=list[ScanLogLine])
def get_logs(limit: int = Query(default=100, le=1000)) -> list[ScanLogLine]:
    with _db() as conn:
        rows = conn.execute("""
            SELECT * FROM scan_logs ORDER BY id DESC LIMIT ?
        """, (limit,)).fetchall()
    return [ScanLogLine(**dict(r)) for r in reversed(rows)]


@app.get("/events")
async def sse_stream() -> StreamingResponse:
    """SSE stream — named events: threat, device, log, agent_status, run_output, system_status."""
    q: asyncio.Queue = asyncio.Queue(maxsize=100)
    _sse_queues.append(q)

    async def generator() -> AsyncGenerator[str, None]:
        # Named connected event
        yield f"event: connected\ndata: {json.dumps({'agents': len(_agent_cache)})}\n\n"
        try:
            while True:
                try:
                    payload = await asyncio.wait_for(q.get(), timeout=30)
                    event_type = payload.get("event", "message")
                    event_data = payload.get("data", {})
                    yield f"event: {event_type}\ndata: {json.dumps(event_data)}\n\n"
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            if q in _sse_queues:
                _sse_queues.remove(q)

    return StreamingResponse(
        generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/threat", response_model=ThreatEvent)
async def ingest_threat(event: ThreatEvent) -> ThreatEvent:
    with _db() as conn:
        cursor = conn.execute("""
            INSERT INTO threat_events (timestamp, agent_id, severity, description, target, action_taken)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (event.timestamp, event.agent_id, event.severity.upper(),
              event.description, event.target, event.action_taken))
        event.id = cursor.lastrowid
        conn.commit()
    with _db() as conn:
        conn.execute("""
            INSERT INTO scan_logs (timestamp, agent_id, message, level)
            VALUES (?, ?, ?, ?)
        """, (event.timestamp, event.agent_id,
              f"[{event.severity}] {event.description}", "warn"))
        conn.commit()
    await _push_sse("threat", event.model_dump())
    return event


@app.post("/device", response_model=DeviceRecord)
async def upsert_device(device: DeviceRecord) -> DeviceRecord:
    mac = device.mac.upper()
    now = _now()
    with _db() as conn:
        existing = conn.execute("SELECT first_seen FROM devices WHERE mac=?", (mac,)).fetchone()
        first_seen = existing["first_seen"] if existing else now
        conn.execute("""
            INSERT INTO devices (mac, name, protocol, rssi, manufacturer, risk_level, first_seen, last_seen, lat, lng, tags, trusted)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(mac) DO UPDATE SET
                name=excluded.name, protocol=excluded.protocol, rssi=excluded.rssi,
                manufacturer=excluded.manufacturer,
                risk_level=excluded.risk_level, last_seen=excluded.last_seen,
                lat=excluded.lat, lng=excluded.lng, tags=excluded.tags
        """, (mac, device.name, device.protocol, device.rssi, device.manufacturer,
              device.risk_level.upper(), first_seen, now, device.lat, device.lng,
              json.dumps(device.tags), int(device.trusted)))
        conn.commit()
    device.mac = mac
    device.first_seen = first_seen
    device.last_seen = now
    await _push_sse("device", device.model_dump())
    return device


@app.post("/log", response_model=ScanLogLine)
async def ingest_log(line: ScanLogLine) -> ScanLogLine:
    with _db() as conn:
        cursor = conn.execute("""
            INSERT INTO scan_logs (timestamp, agent_id, message, level)
            VALUES (?, ?, ?, ?)
        """, (line.timestamp, line.agent_id, line.message, line.level))
        line.id = cursor.lastrowid
        conn.execute("DELETE FROM scan_logs WHERE id <= (SELECT MAX(id) - 1000 FROM scan_logs)")
        conn.commit()
    await _push_sse("log", line.model_dump())
    return line


@app.post("/run", response_model=RunResponse)
async def run_agent(req: RunRequest) -> RunResponse:
    if req.agent_id not in AGENTS:
        raise HTTPException(status_code=400, detail=f"Unknown agent_id: {req.agent_id}")

    info = AGENTS[req.agent_id]
    base_url = f"http://localhost:{info['port']}"

    await ingest_log(ScanLogLine(
        agent_id=req.agent_id,
        message=f"→ {req.prompt[:200]}",
        level="info",
    ))

    # Auto-start agent if it isn't running
    cached = _agent_cache.get(req.agent_id)
    if not cached or cached.status in ("configured", "unreachable"):
        await _ensure_agent_running(req.agent_id)

    # Dispatch in background — response arrives via SSE run_output events
    asyncio.create_task(_run_agent_adk(req.agent_id, base_url, req.prompt))

    return RunResponse(status="started", agent_id=req.agent_id, message="Task dispatched")


async def _run_agent_adk_capture(agent_id: str, base_url: str, prompt: str) -> tuple[str, str | None]:
    """Run an agent prompt and return (output_text, error_message). Does NOT push run_output SSE."""
    user_id = "wismas_chain"
    collected: list[str] = []
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as session:
            session_url = f"{base_url}/apps/app/users/{user_id}/sessions"
            async with session.post(session_url, json={}) as resp:
                if resp.status not in (200, 201):
                    err = await resp.text()
                    return "", f"Session error {resp.status}: {err[:200]}"
                session_id = (await resp.json())["id"]

            run_payload = {
                "appName": "app", "userId": user_id, "sessionId": session_id,
                "newMessage": {"parts": [{"text": prompt}], "role": "user"},
            }
            async with session.post(f"{base_url}/run_sse", json=run_payload) as resp:
                if resp.status != 200:
                    err = await resp.text()
                    return "", f"Run error {resp.status}: {err[:200]}"
                buf = ""
                async for chunk in resp.content.iter_chunked(1024):
                    buf += chunk.decode("utf-8", errors="replace")
                    while "\n\n" in buf:
                        block, buf = buf.split("\n\n", 1)
                        for line in block.splitlines():
                            if not line.startswith("data:"):
                                continue
                            raw = line[5:].strip()
                            if not raw:
                                continue
                            try:
                                event = json.loads(raw)
                                text = _extract_adk_text(event)
                                if text:
                                    collected.append(text)
                            except Exception:
                                pass
        return "".join(collected), None
    except aiohttp.ClientConnectorError:
        return "", f"Agent unreachable at {base_url}"
    except Exception as e:
        return "", str(e)


async def _run_agent_adk(agent_id: str, base_url: str, prompt: str) -> None:
    """Send a prompt to an ADK api_server agent and stream the response as run_output SSE events."""
    user_id = "wismas_user"

    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=180)) as session:
            # Step 1 — create a fresh session for this run
            session_url = f"{base_url}/apps/app/users/{user_id}/sessions"
            async with session.post(session_url, json={}) as resp:
                if resp.status not in (200, 201):
                    err = await resp.text()
                    raise RuntimeError(f"Session creation failed ({resp.status}): {err[:200]}")
                session_data = await resp.json()
                session_id = session_data["id"]

            # Step 2 — run the prompt via /run_sse (streaming SSE) or /run (batch)
            run_payload = {
                "appName": "app",
                "userId": user_id,
                "sessionId": session_id,
                "newMessage": {
                    "parts": [{"text": prompt}],
                    "role": "user",
                },
            }

            # Use /run_sse for streaming — each SSE event is a JSON-encoded ADK event
            async with session.post(f"{base_url}/run_sse", json=run_payload) as resp:
                if resp.status != 200:
                    err = await resp.text()
                    await _push_sse("run_output", {"text": f"[ERROR {resp.status}] {err[:400]}"})
                    await ingest_log(ScanLogLine(agent_id=agent_id, message=f"Run error {resp.status}: {err[:200]}", level="error"))
                    return

                # Parse the SSE stream from the agent
                buf = ""
                async for chunk in resp.content.iter_chunked(1024):
                    buf += chunk.decode("utf-8", errors="replace")
                    while "\n\n" in buf:
                        block, buf = buf.split("\n\n", 1)
                        for line in block.splitlines():
                            if not line.startswith("data:"):
                                continue
                            raw = line[5:].strip()
                            if not raw:
                                continue
                            try:
                                event = json.loads(raw)
                                text = _extract_adk_text(event)
                                if text:
                                    await _push_sse("run_output", {"text": text})
                                    await ingest_log(ScanLogLine(
                                        agent_id=agent_id,
                                        message=text[:300],
                                        level="info",
                                    ))
                            except Exception:
                                pass

    except aiohttp.ClientConnectorError:
        # Agent offline — try to start it and retry once
        started = await _ensure_agent_running(agent_id)
        if started:
            await asyncio.sleep(5)  # give it time to come up
            asyncio.create_task(_run_agent_adk(agent_id, base_url, prompt))
            return
        msg = f"Agent {agent_id} is not configured — no agent directory found"
        await _push_sse("run_output", {"text": f"[OFFLINE] {msg}"})
        await _push_sse("run_end", {"agent_id": agent_id, "status": "error", "message": msg})
        await ingest_log(ScanLogLine(agent_id=agent_id, message=msg, level="warn"))
        return
    except Exception as e:
        msg = str(e)
        await _push_sse("run_output", {"text": f"[ERROR] {msg}"})
        await _push_sse("run_end", {"agent_id": agent_id, "status": "error", "message": msg})
        await ingest_log(ScanLogLine(agent_id=agent_id, message=msg[:300], level="error"))
        return
    await _push_sse("run_end", {"agent_id": agent_id, "status": "ok"})


def _extract_adk_text(event: dict) -> str:
    """Pull displayable text out of an ADK SSE event dict."""
    # ADK events have a 'content' field with parts, or a 'text' shortcut
    text_parts: list[str] = []
    content = event.get("content") or {}
    for part in content.get("parts") or []:
        t = part.get("text")
        if t:
            text_parts.append(t)
    # Some events carry top-level text
    if not text_parts and event.get("text"):
        text_parts.append(event["text"])
    return "\n".join(text_parts)


async def _stream_proc_output(proc: subprocess.Popen, agent_id: str, is_run_output: bool = True) -> None:
    if proc.stdout is None:
        return
    loop = asyncio.get_event_loop()
    while True:
        line = await loop.run_in_executor(None, proc.stdout.readline)
        if not line:
            break
        stripped = line.rstrip()
        if stripped:
            await ingest_log(ScanLogLine(agent_id=agent_id, message=stripped, level="info"))
            if is_run_output:
                await _push_sse("run_output", {"text": stripped})
    proc.wait()
    await ingest_log(ScanLogLine(
        agent_id=agent_id,
        message=f"Process exited (code {proc.returncode})",
        level="info" if proc.returncode == 0 else "warn",
    ))


@app.patch("/device/{mac}/trust", response_model=DeviceRecord)
async def toggle_trust(mac: str) -> DeviceRecord:
    mac = mac.upper()
    with _db() as conn:
        row = conn.execute("SELECT trusted FROM devices WHERE mac=?", (mac,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Device {mac} not found")
        new_trusted = 1 if not row["trusted"] else 0
        conn.execute("UPDATE devices SET trusted=? WHERE mac=?", (new_trusted, mac))
        conn.commit()

    device = _fetch_device(mac)
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {mac} not found after update")

    await _push_sse("device", device.model_dump())
    return device


@app.post("/device/{mac}/isolate")
async def isolate_device(mac: str) -> dict:
    mac = mac.upper()
    await ingest_log(ScanLogLine(
        agent_id="command_center",
        message=f"ISOLATE requested for device {mac}",
        level="warn",
    ))
    await _push_sse("device_isolate", {"mac": mac, "timestamp": _now()})
    return {"mac": mac, "status": "isolation_requested", "timestamp": _now()}


# ---------------------------------------------------------------------------
# Agent registry — groups + tool schemas (dynamic, from tools.py)
# ---------------------------------------------------------------------------

@app.get("/agents/registry")
async def agent_registry() -> dict:
    """Return all agents with group, color, and tool count. Source of truth for UI grouping."""
    result = []
    seen_groups: list[str] = []
    for agent_id, info in AGENTS.items():
        group_meta = AGENT_GROUPS.get(agent_id, {"group": "Core", "color": "#00ff9d"})
        tools = _parse_tools_py(agent_id)
        cached = _agent_cache.get(agent_id)
        group_name = group_meta["group"]
        if group_name not in seen_groups:
            seen_groups.append(group_name)
        result.append({
            "agent_id": agent_id,
            "name": info["name"],
            "port": info["port"],
            "model": info["model"],
            "group": group_name,
            "color": group_meta["color"],
            "tool_count": len(tools),
            "status": cached.status if cached else "unreachable",
            "running": cached.running if cached else False,
        })
    return {"agents": result, "total": len(result), "groups": seen_groups}


@app.get("/agents/{agent_id}/tools")
async def get_agent_tools(agent_id: str) -> dict:
    """Return structured tool schemas for an agent, parsed from its tools.py."""
    if agent_id not in AGENTS:
        raise HTTPException(status_code=404, detail=f"Unknown agent: {agent_id}")
    tools = _parse_tools_py(agent_id)
    return {
        "agent_id": agent_id,
        "tool_count": len(tools),
        "tools": tools,
    }


# ---------------------------------------------------------------------------
# Chain execution — multi-step with validation + escalation
# ---------------------------------------------------------------------------

class ChainStep(BaseModel):
    agent_id: str
    tool: str = ""
    params: dict[str, Any] = Field(default_factory=dict)
    prompt: str = ""          # explicit prompt overrides tool+params
    on_failure: str = "escalate"  # escalate|stop|skip


class ChainRequest(BaseModel):
    name: str = "unnamed"
    steps: list[ChainStep]


class ChainStepResult(BaseModel):
    step_index: int
    agent_id: str
    tool: str = ""
    prompt: str
    status: str  # success|skipped|escalated|failed
    output: str = ""
    error: str = ""
    escalated_to: str = ""


class ChainResponse(BaseModel):
    chain_id: str
    name: str
    status: str
    steps: list[ChainStepResult]
    executed_at: str = ""


def _build_prompt_from_step(step: ChainStep) -> str:
    if step.prompt:
        return step.prompt
    if not step.tool:
        return ""
    parts = [step.tool]
    for k, v in step.params.items():
        parts.append(f"{k}={v}")
    return " ".join(parts)


async def _dispatch_with_escalation(
    agent_id: str,
    prompt: str,
    on_failure: str,
) -> ChainStepResult:
    """Try to dispatch a prompt. If agent offline and on_failure=escalate,
    auto-start the agent or reroute to security_orchestrator."""
    info = AGENTS.get(agent_id)
    if not info:
        return ChainStepResult(
            step_index=-1, agent_id=agent_id, prompt=prompt,
            status="failed",
        )

    base_url = f"http://localhost:{info['port']}"
    cached = _agent_cache.get(agent_id)
    agent_online = cached and cached.status == "healthy"

    # Always try to auto-start if not online
    if not agent_online:
        await _ensure_agent_running(agent_id)
        await asyncio.sleep(4)
        cached = _agent_cache.get(agent_id)
        agent_online = cached and cached.status == "healthy"

    if not agent_online and on_failure == "escalate":
        # Auto-start the agent
        await ingest_log(ScanLogLine(
            agent_id="chain_runner",
            message=f"[CHAIN] {agent_id} offline — attempting auto-start",
            level="warn",
        ))
        started = await _ensure_agent_running(agent_id)
        if started:
            await asyncio.sleep(4)  # brief startup window

        # Re-check after start attempt
        cached2 = _agent_cache.get(agent_id)
        agent_online = cached2 and cached2.status == "healthy"

        if not agent_online:
            # Escalate to security_orchestrator — synchronous capture
            orch_info = AGENTS.get("security_orchestrator")
            if orch_info:
                orch_cached = _agent_cache.get("security_orchestrator")
                if orch_cached and orch_cached.status == "healthy":
                    escalated_prompt = f"[ESCALATED from {agent_id}] {prompt}"
                    orch_url = f"http://localhost:{orch_info['port']}"
                    await ingest_log(ScanLogLine(
                        agent_id="chain_runner",
                        message=f"[CHAIN] Escalated to security_orchestrator: {prompt[:100]}",
                        level="warn",
                    ))
                    output, err = await _run_agent_adk_capture("security_orchestrator", orch_url, escalated_prompt)
                    return ChainStepResult(
                        step_index=-1, agent_id=agent_id, prompt=prompt,
                        status="escalated", escalated_to="security_orchestrator",
                        output=output, error=err or "",
                    )

            return ChainStepResult(
                step_index=-1, agent_id=agent_id, prompt=prompt, status="failed",
                error="Agent offline and escalation unavailable",
            )

    # Run synchronously and capture output
    output, err = await _run_agent_adk_capture(agent_id, base_url, prompt)
    if err and not output:
        return ChainStepResult(
            step_index=-1, agent_id=agent_id, prompt=prompt, status="failed", error=err,
        )
    return ChainStepResult(
        step_index=-1, agent_id=agent_id, prompt=prompt,
        status="success", output=output, error=err or "",
    )


@app.post("/chain", response_model=ChainResponse)
async def run_chain(req: ChainRequest) -> ChainResponse:
    """Execute a sequence of agent tool calls with auto-escalation on failure."""
    chain_id = str(uuid.uuid4())[:8]
    results: list[ChainStepResult] = []

    await ingest_log(ScanLogLine(
        agent_id="chain_runner",
        message=f"[CHAIN:{chain_id}] Starting '{req.name}' — {len(req.steps)} steps",
        level="info",
    ))
    await _push_sse("chain_status", {
        "chain_id": chain_id, "name": req.name,
        "status": "running", "total_steps": len(req.steps),
    })

    for i, step in enumerate(req.steps):
        if step.on_failure == "skip" and i > 0 and results[-1].status in ("failed",):
            results.append(ChainStepResult(
                step_index=i, agent_id=step.agent_id, prompt="", status="skipped",
            ))
            continue

        prompt = _build_prompt_from_step(step)
        result = await _dispatch_with_escalation(step.agent_id, prompt, step.on_failure)
        result.step_index = i
        results.append(result)

        await _push_sse("chain_step", {
            "chain_id": chain_id, "step_index": i, "total": len(req.steps),
            "agent_id": step.agent_id, "tool": step.tool,
            "status": result.status, "error": result.error or "",
        })

        if result.status == "failed" and step.on_failure == "stop":
            break

    overall = "complete"
    if any(r.status == "failed" for r in results):
        overall = "partial"

    executed_at = _now()
    chain_record = {
        "chain_id": chain_id,
        "name": req.name,
        "status": overall,
        "executed_at": executed_at,
        "steps": [r.model_dump() for r in results],
    }
    _save_chain(chain_record)

    await _push_sse("chain_status", {
        "chain_id": chain_id, "name": req.name, "status": overall,
    })

    return ChainResponse(
        chain_id=chain_id,
        name=req.name or "",
        status=overall,
        steps=results,
        executed_at=executed_at,
    )


@app.get("/chains")
async def get_chains(limit: int = Query(default=20, le=100)) -> list[dict]:
    """Return recent executed chains from the registry."""
    chains = _load_chains()
    return chains[-limit:]


# ---------------------------------------------------------------------------
# Scanner — interfaces, scan dispatch, status
# ---------------------------------------------------------------------------

class ScanRequest(BaseModel):
    type: str = "wifi"          # wifi|ble|all|airodump|nmap|bettercap|tshark|monitor_on|monitor_off
    interface: str = "wlan0"
    duration: int = 15
    target: str = "192.168.1.0/24"
    nmap_profile: str = "quick" # quick|stealth|service|vuln|full|udp|iot
    bettercap_preset: str = "recon"  # net|arp|wifi|ble|recon
    capture_filter: str = ""


class DeviceActionRequest(BaseModel):
    interface: str = "wlan0mon"
    bssid: str = ""


# Maps scan type → (agent_id, prompt template)
_SCAN_AGENT_MAP: dict[str, tuple[str, str]] = {
    "wifi":        ("wireless_discovery",    "scan_wifi interface={interface} duration={duration}"),
    "ble":         ("wireless_discovery",    "scan_ble duration={duration}"),
    "all":         ("wireless_discovery",    "scan_all interface={interface} ble_duration={duration}"),
    "airodump":    ("security_orchestrator", "run_airodump interface={interface} duration_secs={duration}"),
    "nmap":        ("security_orchestrator", "run_nmap_scan target={target} profile={nmap_profile}"),
    "bettercap":   ("security_orchestrator", "run_bettercap_scan interface={interface} preset={bettercap_preset} timeout_secs={duration}"),
    "tshark":      ("traffic_analysis",      "capture_traffic interface={interface} duration={duration}"),
    "monitor_on":  ("security_orchestrator", "set_monitor_mode interface={interface} action=enable"),
    "monitor_off": ("security_orchestrator", "set_monitor_mode interface={interface} action=disable"),
}


_SCAN_PARAMS: dict[str, list[str]] = {
    "wifi":        ["interface", "duration"],
    "ble":         ["duration"],
    "all":         ["interface", "duration"],
    "airodump":    ["interface", "duration"],
    "nmap":        ["target", "nmap_profile"],
    "bettercap":   ["interface", "bettercap_preset", "duration"],
    "tshark":      ["interface", "duration", "capture_filter"],
    "monitor_on":  ["interface"],
    "monitor_off": ["interface"],
}

_SCAN_NEEDS_MONITOR: set[str] = {"airodump"}


@app.get("/scan/types")
async def get_scan_types() -> dict:
    """Return supported scan types with agent routing and parameter requirements."""
    types = []
    for scan_type, (agent_id, tmpl) in _SCAN_AGENT_MAP.items():
        types.append({
            "type": scan_type,
            "agent_id": agent_id,
            "params": _SCAN_PARAMS.get(scan_type, []),
            "needs_monitor": scan_type in _SCAN_NEEDS_MONITOR,
            "prompt_template": tmpl,
        })
    return {"types": types}


@app.get("/interfaces")
async def list_interfaces() -> dict:
    """List network interfaces with wireless/up status."""
    ifaces: list[dict] = []
    wireless_names: set[str] = set()

    try:
        r = subprocess.run(["ip", "link", "show"], capture_output=True, text=True, timeout=5)
        for line in r.stdout.splitlines():
            if not line or line.startswith(" "):
                continue
            if ": " not in line:
                continue
            parts = line.split(": ", 2)
            if len(parts) < 2:
                continue
            name = parts[1].split("@")[0].strip()
            if name == "lo":
                continue
            up = "LOWER_UP" in line or (",UP," in line)
            ifaces.append({"name": name, "up": up})
    except Exception:
        pass

    try:
        r2 = subprocess.run(["iwconfig"], capture_output=True, text=True, timeout=5)
        for line in r2.stdout.splitlines():
            if line and not line.startswith(" "):
                tok = line.split()
                if tok and "no wireless" not in line.lower():
                    wireless_names.add(tok[0])
    except Exception:
        pass

    return {
        "interfaces": [
            {
                **i,
                "wireless": (
                    i["name"] in wireless_names
                    or i["name"].startswith(("wl", "mon", "wlan", "ath"))
                ),
            }
            for i in ifaces
        ]
    }


@app.post("/scan")
async def start_scan(req: ScanRequest) -> dict:
    """Dispatch a scan to the appropriate agent and track it in _active_scans."""
    if req.type not in _SCAN_AGENT_MAP:
        raise HTTPException(status_code=400, detail=f"Unknown scan type: {req.type}. Valid: {list(_SCAN_AGENT_MAP)}")

    agent_id, tmpl = _SCAN_AGENT_MAP[req.type]
    prompt = tmpl.format(
        interface=req.interface,
        duration=req.duration,
        target=req.target,
        nmap_profile=req.nmap_profile,
        bettercap_preset=req.bettercap_preset,
        capture_filter=req.capture_filter,
    )

    scan_id = str(uuid.uuid4())[:8]
    _active_scans[scan_id] = {
        "scan_id": scan_id,
        "type": req.type,
        "agent_id": agent_id,
        "interface": req.interface,
        "started_at": _now(),
        "status": "running",
    }

    await _push_sse("scan_status", {**_active_scans[scan_id]})
    await ingest_log(ScanLogLine(
        agent_id=agent_id,
        message=f"[SCAN:{req.type.upper()}] Starting on {req.interface}",
        level="info",
    ))

    async def _on_device(dev: dict) -> None:
        await ingest_device(DeviceRecord(
            mac=dev["mac"],
            name=dev.get("name", "Unknown"),
            protocol=dev.get("protocol", "unknown"),
            rssi=dev.get("rssi", 0),
            manufacturer=dev.get("manufacturer", ""),
            risk_level="UNKNOWN",
            tags=dev.get("tags", []),
        ))

    async def _on_log(msg: str, level: str = "info") -> None:
        await ingest_log(ScanLogLine(agent_id=agent_id, message=msg, level=level))
        await _push_sse("run_output", {"text": msg})

    # Native scan: BLE and WiFi run directly — no LLM agent needed
    if req.type == "ble":
        async def _run_native_ble() -> None:
            await _native_ble(req.duration, _on_device, _on_log)
            _active_scans[scan_id]["status"] = "complete"
            await _push_sse("scan_status", {**_active_scans[scan_id]})
        asyncio.create_task(_run_native_ble())
    elif req.type == "wifi":
        async def _run_native_wifi() -> None:
            await _native_wifi(req.interface, _on_device, _on_log)
            _active_scans[scan_id]["status"] = "complete"
            await _push_sse("scan_status", {**_active_scans[scan_id]})
        asyncio.create_task(_run_native_wifi())
    else:
        # Agent-routed scans (nmap, bettercap, tshark, airodump, etc.)
        info = AGENTS.get(agent_id)
        if not info:
            _active_scans[scan_id]["status"] = "error"
            raise HTTPException(status_code=500, detail=f"Agent not in registry: {agent_id}")
        base_url = f"http://localhost:{info['port']}"

        async def _run_and_track() -> None:
            try:
                await _run_agent_adk(agent_id, base_url, prompt)
            finally:
                _active_scans[scan_id]["status"] = "complete"
                await _push_sse("scan_status", {**_active_scans[scan_id]})

        asyncio.create_task(_run_and_track())

    return {
        "scan_id": scan_id,
        "agent_id": agent_id,
        "status": "running",
        "type": req.type,
        "prompt": prompt,
    }


@app.get("/scan/status")
async def get_scan_status() -> dict:
    """Return all tracked scans (running + recently completed)."""
    # Prune completed scans older than 2 min
    now_ts = datetime.now(timezone.utc).timestamp()
    to_prune = []
    for sid, s in _active_scans.items():
        if s["status"] in ("complete", "error"):
            try:
                started = datetime.fromisoformat(s["started_at"].replace("Z", "+00:00")).timestamp()
                if now_ts - started > 120:
                    to_prune.append(sid)
            except Exception:
                to_prune.append(sid)
    for sid in to_prune:
        _active_scans.pop(sid, None)

    running = [s for s in _active_scans.values() if s["status"] == "running"]
    return {
        "scans": list(_active_scans.values()),
        "running_count": len(running),
        "scan_types": list(_SCAN_AGENT_MAP.keys()),
    }


# ---------------------------------------------------------------------------
# Device actions — fingerprint, block, deauth
# ---------------------------------------------------------------------------

@app.post("/device/{mac}/fingerprint")
async def fingerprint_device_endpoint(mac: str) -> dict:
    mac = mac.upper()
    agent_id = "fingerprinting"
    info = AGENTS.get(agent_id)
    if not info:
        raise HTTPException(status_code=500, detail="Fingerprinting agent not configured")
    base_url = f"http://localhost:{info['port']}"
    asyncio.create_task(_run_agent_adk(agent_id, base_url, f"fingerprint_device mac={mac}"))
    await ingest_log(ScanLogLine(agent_id=agent_id, message=f"Fingerprinting {mac}", level="info"))
    return {"mac": mac, "status": "fingerprinting_started", "agent_id": agent_id}


@app.post("/device/{mac}/block")
async def block_device_endpoint(mac: str) -> dict:
    mac = mac.upper()
    agent_id = "neutralization"
    info = AGENTS.get(agent_id)
    if not info:
        raise HTTPException(status_code=500, detail="Neutralization agent not configured")
    base_url = f"http://localhost:{info['port']}"
    asyncio.create_task(_run_agent_adk(agent_id, base_url, f"block_mac mac={mac}"))
    await ingest_log(ScanLogLine(agent_id=agent_id, message=f"BLOCK requested for {mac}", level="warn"))
    await _push_sse("device_action", {"mac": mac, "action": "block", "timestamp": _now()})
    return {"mac": mac, "status": "block_requested", "agent_id": agent_id}


@app.post("/device/{mac}/deauth")
async def deauth_device_endpoint(mac: str, req: DeviceActionRequest = DeviceActionRequest()) -> dict:
    mac = mac.upper()
    agent_id = "neutralization"
    info = AGENTS.get(agent_id)
    if not info:
        raise HTTPException(status_code=500, detail="Neutralization agent not configured")
    base_url = f"http://localhost:{info['port']}"
    prompt = f"deauth_device mac={mac} interface={req.interface}"
    asyncio.create_task(_run_agent_adk(agent_id, base_url, prompt))
    await ingest_log(ScanLogLine(agent_id=agent_id, message=f"DEAUTH requested for {mac}", level="warn"))
    await _push_sse("device_action", {"mac": mac, "action": "deauth", "timestamp": _now()})
    return {"mac": mac, "status": "deauth_requested", "agent_id": agent_id}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002, log_level="info")
