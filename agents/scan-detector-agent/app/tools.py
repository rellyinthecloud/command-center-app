from __future__ import annotations

import json
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

EVENT_BRIDGE = "http://localhost:8002"


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class ThreatAlert(BaseModel):
    timestamp: str
    agent_id: str = "offensive_scan_detector"
    severity: str
    description: str
    target: str = ""
    technique: str = ""
    source_mac: str = ""
    proximity: str = "unknown"


class PacketAnomaly(BaseModel):
    type: str
    count: int
    sources: list[str] = Field(default_factory=list)
    description: str
    severity: str = "MEDIUM"


class DetectionResult(BaseModel):
    status: str
    interface: str = ""
    duration_secs: int = 0
    anomalies: list[dict[str, Any]] = Field(default_factory=list)
    alert_count: int = 0
    raw_summary: str = ""
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"))


# ---------------------------------------------------------------------------
# Port scan detection
# ---------------------------------------------------------------------------

def detect_port_scan(interface: str = "eth0", duration: int = 30) -> dict[str, Any]:
    """Monitor network traffic to detect active port scanning and SYN flood patterns.

    Args:
        interface: Network interface to monitor (e.g. eth0, wlan0).
        duration: How many seconds to monitor (default 30).

    Returns:
        dict with detected scan sources, packet counts, severity, and description.
    """
    if not shutil.which("tshark"):
        return {"status": "error", "message": "tshark not installed. Run: sudo apt install tshark"}

    try:
        result = subprocess.run(
            [
                "sudo", "tshark",
                "-i", interface,
                "-a", f"duration:{duration}",
                "-q",
                "-z", "conv,tcp",
            ],
            capture_output=True, text=True, timeout=duration + 15,
        )
        raw = result.stdout or ""

        # Count unique destinations per source — high counts indicate scanning
        src_counts: dict[str, int] = {}
        for line in raw.splitlines():
            parts = line.split()
            if len(parts) >= 4 and "." in parts[0]:
                src = parts[0].rsplit(".", 1)[0]  # strip port
                src_counts[src] = src_counts.get(src, 0) + 1

        anomalies: list[dict[str, Any]] = []
        for src, count in src_counts.items():
            if count >= 20:
                severity = "CRITICAL" if count >= 100 else "HIGH" if count >= 50 else "MEDIUM"
                anomaly = PacketAnomaly(
                    type="port_scan",
                    count=count,
                    sources=[src],
                    description=f"Possible port scan from {src}: {count} unique TCP conversations",
                    severity=severity,
                )
                anomalies.append(anomaly.model_dump())
                _post_threat(
                    severity=severity,
                    description=f"Port scan detected from {src} ({count} TCP conversations in {duration}s)",
                    target=interface,
                )

        return DetectionResult(
            status="ok",
            interface=interface,
            duration_secs=duration,
            anomalies=anomalies,
            alert_count=len(anomalies),
            raw_summary=raw[:2000],
        ).model_dump()

    except subprocess.TimeoutExpired:
        return {"status": "timeout", "interface": interface}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Probe request storm detection
# ---------------------------------------------------------------------------

def detect_probe_storm(interface: str = "wlan0", duration: int = 20) -> dict[str, Any]:
    """Detect WiFi probe request storms — a sign of active device enumeration or karma attacks.

    Monitors for devices sending unusually high numbers of probe requests which
    indicates aggressive nearby device scanning or rogue AP hunting.

    Args:
        interface: WiFi interface to monitor (can be in monitor mode).
        duration: How many seconds to capture (default 20).

    Returns:
        dict with probe senders, request counts, and threat assessments.
    """
    if not shutil.which("tshark"):
        return {"status": "error", "message": "tshark not installed."}

    try:
        result = subprocess.run(
            [
                "sudo", "tshark",
                "-i", interface,
                "-a", f"duration:{duration}",
                "-Y", "wlan.fc.type_subtype == 4",  # probe requests
                "-T", "fields",
                "-e", "frame.time_epoch",
                "-e", "wlan.sa",
                "-e", "wlan_mgt.ssid",
            ],
            capture_output=True, text=True, timeout=duration + 15,
        )
        raw = result.stdout or ""

        mac_counts: dict[str, int] = {}
        for line in raw.splitlines():
            parts = line.split("\t")
            if len(parts) >= 2 and parts[1]:
                mac = parts[1].strip()
                mac_counts[mac] = mac_counts.get(mac, 0) + 1

        anomalies: list[dict[str, Any]] = []
        for mac, count in mac_counts.items():
            if count >= 10:
                severity = "HIGH" if count >= 50 else "MEDIUM"
                anomaly = PacketAnomaly(
                    type="probe_storm",
                    count=count,
                    sources=[mac],
                    description=f"MAC {mac} sent {count} probe requests in {duration}s — possible device enumeration",
                    severity=severity,
                )
                anomalies.append(anomaly.model_dump())
                _post_threat(
                    severity=severity,
                    description=f"WiFi probe storm from {mac}: {count} probes in {duration}s",
                    target=interface,
                )

        return DetectionResult(
            status="ok",
            interface=interface,
            duration_secs=duration,
            anomalies=anomalies,
            alert_count=len(anomalies),
            raw_summary=raw[:1500],
        ).model_dump()

    except subprocess.TimeoutExpired:
        return {"status": "timeout", "interface": interface}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Deauthentication attack detection
# ---------------------------------------------------------------------------

def detect_deauth_attack(interface: str = "wlan0mon", duration: int = 20) -> dict[str, Any]:
    """Detect deauthentication frames — the signature of WiFi deauth attacks.

    Deauth frames are used in attacks that force clients to disconnect from APs,
    typically to capture handshakes or enable rogue AP interception.

    Args:
        interface: WiFi interface in monitor mode (e.g. wlan0mon).
        duration: How many seconds to monitor (default 20).

    Returns:
        dict with deauth frame sources, targets, counts, and severity.
    """
    if not shutil.which("tshark"):
        return {"status": "error", "message": "tshark not installed."}

    try:
        result = subprocess.run(
            [
                "sudo", "tshark",
                "-i", interface,
                "-a", f"duration:{duration}",
                "-Y", "wlan.fc.type_subtype == 12",  # deauth frames
                "-T", "fields",
                "-e", "frame.time_epoch",
                "-e", "wlan.sa",
                "-e", "wlan.da",
                "-e", "wlan.bssid",
            ],
            capture_output=True, text=True, timeout=duration + 15,
        )
        raw = result.stdout or ""
        lines = [l for l in raw.splitlines() if l.strip()]

        anomalies: list[dict[str, Any]] = []
        if len(lines) >= 3:
            sources = list({l.split("\t")[1].strip() for l in lines if len(l.split("\t")) > 1})
            severity = "CRITICAL" if len(lines) >= 20 else "HIGH"
            anomaly = PacketAnomaly(
                type="deauth_attack",
                count=len(lines),
                sources=sources[:10],
                description=f"{len(lines)} deauth frames detected in {duration}s — active deauth attack in progress",
                severity=severity,
            )
            anomalies.append(anomaly.model_dump())
            _post_threat(
                severity=severity,
                description=f"Deauthentication attack: {len(lines)} frames from {len(sources)} source(s)",
                target=interface,
            )

        return DetectionResult(
            status="ok",
            interface=interface,
            duration_secs=duration,
            anomalies=anomalies,
            alert_count=len(anomalies),
            raw_summary=raw[:1500],
        ).model_dump()

    except subprocess.TimeoutExpired:
        return {"status": "timeout", "interface": interface}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# BLE aggressive scan detection
# ---------------------------------------------------------------------------

def detect_ble_enumeration(duration: int = 15) -> dict[str, Any]:
    """Detect aggressive BLE device enumeration — rapid connection attempts to multiple devices.

    Uses btmon to monitor Bluetooth HCI events and identify scanners that are
    rapidly querying multiple BLE devices in succession.

    Args:
        duration: How many seconds to monitor HCI events (default 15).

    Returns:
        dict with suspicious BLE scanners, connection attempt rates, and severity.
    """
    if not shutil.which("btmon"):
        return {"status": "error", "message": "btmon not found. Install bluez tools: sudo apt install bluez"}

    try:
        result = subprocess.run(
            ["sudo", "timeout", str(duration), "btmon", "--write", "/dev/null"],
            capture_output=True, text=True, timeout=duration + 10,
        )
        raw = (result.stdout or "") + (result.stderr or "")

        le_scan_count = raw.count("LE Scan")
        connection_count = raw.count("LE Create Connection")

        anomalies: list[dict[str, Any]] = []
        if le_scan_count >= 30 or connection_count >= 10:
            severity = "HIGH" if connection_count >= 10 else "MEDIUM"
            anomaly = PacketAnomaly(
                type="ble_enumeration",
                count=le_scan_count + connection_count,
                sources=[],
                description=(
                    f"Aggressive BLE scanning detected: {le_scan_count} LE scans, "
                    f"{connection_count} connection attempts in {duration}s"
                ),
                severity=severity,
            )
            anomalies.append(anomaly.model_dump())
            _post_threat(
                severity=severity,
                description=f"BLE enumeration: {le_scan_count} scans + {connection_count} connection attempts in {duration}s",
                target="bluetooth",
            )

        return DetectionResult(
            status="ok",
            duration_secs=duration,
            anomalies=anomalies,
            alert_count=len(anomalies),
            raw_summary=f"LE scans: {le_scan_count}, LE connections: {connection_count}",
        ).model_dump()

    except subprocess.TimeoutExpired:
        return {"status": "timeout", "duration": duration}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Get recent threat alerts
# ---------------------------------------------------------------------------

def get_recent_threats(limit: int = 20, min_severity: str = "LOW") -> dict[str, Any]:
    """Fetch recent threat events from the event bridge.

    Args:
        limit: Maximum number of threats to return (default 20).
        min_severity: Minimum severity level — LOW, MEDIUM, HIGH, CRITICAL (default LOW).

    Returns:
        dict with threat events list and count.
    """
    url = f"{EVENT_BRIDGE}/threats?limit={limit}&min_severity={min_severity}"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read())
        return {"status": "ok", "count": len(data), "threats": data}
    except Exception as e:
        return {"status": "error", "message": str(e), "threats": []}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _post_threat(severity: str, description: str, target: str = "") -> None:
    payload = json.dumps({
        "agent_id": "offensive_scan_detector",
        "severity": severity,
        "description": description,
        "target": target,
        "action_taken": "logged",
    }).encode()
    try:
        req = urllib.request.Request(
            f"{EVENT_BRIDGE}/threat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=3)
    except Exception:
        pass
