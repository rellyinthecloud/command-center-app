from __future__ import annotations

import json
import statistics
import urllib.request
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field

EVENT_BRIDGE = "http://localhost:8002"


def _fetch(path: str) -> Any:
    with urllib.request.urlopen(f"{EVENT_BRIDGE}{path}", timeout=8) as r:
        return json.loads(r.read())


class ChartConfig(BaseModel):
    chart_type: str
    title: str
    description: str
    data: dict[str, Any] = Field(default_factory=dict)
    echarts_option: dict[str, Any] = Field(default_factory=dict)


def device_breakdown() -> dict[str, Any]:
    """Analyze device inventory: count by protocol, risk level, and trust status.

    Returns:
        dict with protocol_counts, risk_counts, trust_ratio, total, and a chart config.
    """
    try:
        devices: list[dict] = _fetch("/devices")
    except Exception as e:
        return {"status": "error", "message": str(e)}

    protocol_counts: dict[str, int] = {}
    risk_counts: dict[str, int] = {}
    trusted = 0

    for d in devices:
        p = d.get("protocol", "unknown").upper()
        protocol_counts[p] = protocol_counts.get(p, 0) + 1
        r = d.get("risk_level", "UNKNOWN").upper()
        risk_counts[r] = risk_counts.get(r, 0) + 1
        if d.get("trusted"):
            trusted += 1

    rssi_vals = [d["rssi"] for d in devices if d.get("rssi")]
    rssi_avg = round(statistics.mean(rssi_vals), 1) if rssi_vals else None
    rssi_min = min(rssi_vals) if rssi_vals else None
    rssi_max = max(rssi_vals) if rssi_vals else None

    return {
        "status": "ok",
        "total": len(devices),
        "protocol_counts": protocol_counts,
        "risk_counts": risk_counts,
        "trust_ratio": f"{trusted}/{len(devices)}",
        "rssi_stats": {"avg": rssi_avg, "min": rssi_min, "max": rssi_max},
        "chart_config": ChartConfig(
            chart_type="pie",
            title="Devices by Protocol",
            description=f"{len(devices)} total devices across {len(protocol_counts)} protocols",
            data={"protocol_counts": protocol_counts, "risk_counts": risk_counts},
            echarts_option={
                "series": [{"type": "pie", "data": [{"name": k, "value": v} for k, v in protocol_counts.items()]}]
            },
        ).model_dump(),
    }


def threat_analysis(hours: int = 24) -> dict[str, Any]:
    """Analyze threat log: severity distribution, top sources, recent trend.

    Args:
        hours: Time window to analyze in hours (default 24).

    Returns:
        dict with severity_counts, top_agents, acknowledged_ratio, trend_data.
    """
    try:
        threats: list[dict] = _fetch("/threats?limit=500&include_acked=true")
    except Exception as e:
        return {"status": "error", "message": str(e)}

    cutoff = datetime.now(timezone.utc).timestamp() - (hours * 3600)
    recent = []
    for t in threats:
        try:
            ts = datetime.fromisoformat(t["timestamp"].replace("Z", "+00:00")).timestamp()
            if ts >= cutoff:
                recent.append(t)
        except Exception:
            recent.append(t)

    severity_counts: dict[str, int] = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
    agent_counts: dict[str, int] = {}
    acked = 0

    for t in recent:
        sev = t.get("severity", "LOW").upper()
        severity_counts[sev] = severity_counts.get(sev, 0) + 1
        aid = t.get("agent_id", "unknown")
        agent_counts[aid] = agent_counts.get(aid, 0) + 1
        if t.get("acknowledged"):
            acked += 1

    top_agents = sorted(agent_counts.items(), key=lambda x: x[1], reverse=True)[:5]

    return {
        "status": "ok",
        "window_hours": hours,
        "total_in_window": len(recent),
        "severity_counts": severity_counts,
        "top_sources": [{"agent": a, "count": c} for a, c in top_agents],
        "acknowledged_ratio": f"{acked}/{len(recent)}",
        "risk_score": (
            severity_counts["CRITICAL"] * 10
            + severity_counts["HIGH"] * 4
            + severity_counts["MEDIUM"] * 2
            + severity_counts["LOW"]
        ),
        "chart_config": ChartConfig(
            chart_type="bar",
            title="Threats by Severity",
            description=f"{len(recent)} threats in last {hours}h",
            data={"severity_counts": severity_counts},
            echarts_option={
                "series": [{
                    "type": "bar",
                    "data": [
                        {"name": k, "value": v}
                        for k, v in severity_counts.items()
                    ],
                }]
            },
        ).model_dump(),
    }


def agent_health_summary() -> dict[str, Any]:
    """Summarize agent fleet health: healthy/unreachable counts, running agents.

    Returns:
        dict with healthy_count, unreachable_count, running_agents, health_pct.
    """
    try:
        agents: list[dict] = _fetch("/agents")
    except Exception as e:
        return {"status": "error", "message": str(e)}

    healthy = [a for a in agents if a.get("status") == "healthy"]
    unreachable = [a for a in agents if a.get("status") != "healthy"]
    running = [a for a in agents if a.get("running")]

    return {
        "status": "ok",
        "total": len(agents),
        "healthy_count": len(healthy),
        "unreachable_count": len(unreachable),
        "running_count": len(running),
        "health_pct": round(len(healthy) / len(agents) * 100, 1) if agents else 0,
        "healthy_agents": [a["name"] for a in healthy],
        "unreachable_agents": [a["name"] for a in unreachable],
        "running_agents": [a["name"] for a in running],
    }


def system_kpis() -> dict[str, Any]:
    """Return all key performance indicators in one call.

    Returns:
        dict with system status, device breakdown, threat analysis, agent health.
    """
    try:
        status = _fetch("/status")
    except Exception as e:
        status = {"error": str(e)}

    devices = device_breakdown()
    threats = threat_analysis(hours=1)
    agents = agent_health_summary()

    return {
        "status": "ok",
        "system": status,
        "devices": {
            "total": devices.get("total", 0),
            "protocol_counts": devices.get("protocol_counts", {}),
            "risk_counts": devices.get("risk_counts", {}),
        },
        "threats_1h": {
            "total": threats.get("total_in_window", 0),
            "severity_counts": threats.get("severity_counts", {}),
            "risk_score": threats.get("risk_score", 0),
        },
        "agents": {
            "healthy": agents.get("healthy_count", 0),
            "total": agents.get("total", 0),
            "running": agents.get("running_count", 0),
        },
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def rssi_heatmap_data() -> dict[str, Any]:
    """Generate RSSI-based proximity data for heatmap visualization.

    Returns:
        dict with devices sorted by signal strength with distance estimates.
    """
    try:
        devices: list[dict] = _fetch("/devices")
    except Exception as e:
        return {"status": "error", "message": str(e)}

    def rssi_to_distance_m(rssi: int) -> float:
        if rssi >= -50:
            return 1.0
        if rssi >= -70:
            return round(3.0 * ((-50 - rssi) / 20.0) + 1.0, 1)
        if rssi >= -90:
            return round(15.0 * ((-70 - rssi) / 20.0) + 4.0, 1)
        return 50.0

    result = []
    for d in sorted(devices, key=lambda x: x.get("rssi", -999), reverse=True):
        rssi = d.get("rssi", -90)
        result.append({
            "mac": d["mac"],
            "name": d.get("name", "Unknown"),
            "protocol": d.get("protocol", "unknown"),
            "rssi": rssi,
            "estimated_distance_m": rssi_to_distance_m(rssi),
            "risk_level": d.get("risk_level", "UNKNOWN"),
            "trusted": d.get("trusted", False),
        })

    return {
        "status": "ok",
        "total": len(result),
        "devices": result,
        "summary": {
            "close_range": len([d for d in result if d["estimated_distance_m"] <= 3]),
            "mid_range": len([d for d in result if 3 < d["estimated_distance_m"] <= 15]),
            "far_range": len([d for d in result if d["estimated_distance_m"] > 15]),
        },
    }
