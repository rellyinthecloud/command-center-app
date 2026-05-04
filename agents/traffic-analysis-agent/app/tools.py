from __future__ import annotations
import json
import os
import shutil
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

EVENT_BRIDGE = "http://localhost:8002"
CAPTURE_DIR = Path.home() / "tandemwork" / "captures"

def _now() -> str:
    return datetime.utcnow().isoformat() + "Z"

def _run(cmd: list[str], timeout: int = 60) -> tuple[str, str, int]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout, r.stderr, r.returncode
    except subprocess.TimeoutExpired:
        return "", "timeout", 124
    except FileNotFoundError:
        return "", f"not found: {cmd[0]}", 127

def capture_traffic(interface: str = "wlan0", duration: int = 30) -> dict[str, Any]:
    """Capture live wireless traffic to a PCAP file.
    Args:
        interface: Network interface to capture on (e.g. wlan0, eth0)
        duration: Capture duration in seconds
    """
    CAPTURE_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    outfile = str(CAPTURE_DIR / f"traffic_{ts}.pcap")
    if shutil.which("tshark"):
        _, stderr, rc = _run(["tshark", "-i", interface, "-a", f"duration:{duration}", "-w", outfile], timeout=duration + 10)
    elif shutil.which("tcpdump"):
        _, stderr, rc = _run(["tcpdump", "-i", interface, "-G", str(duration), "-W", "1", "-w", outfile], timeout=duration + 10)
    else:
        return {"error": "tshark/tcpdump not installed", "interface": interface}
    if rc == 0 and os.path.exists(outfile):
        size = os.path.getsize(outfile)
        return {"status": "captured", "file": outfile, "size_bytes": size, "duration": duration, "interface": interface}
    return {"status": "failed", "stderr": stderr[:300], "interface": interface}

def analyze_traffic(filepath: str) -> dict[str, Any]:
    """Analyze a PCAP file for traffic statistics and anomalies.
    Args:
        filepath: Path to PCAP file
    """
    if not os.path.exists(filepath):
        return {"error": f"file not found: {filepath}"}
    if shutil.which("tshark"):
        stdout, _, _ = _run(["tshark", "-r", filepath, "-q", "-z", "conv,eth", "-z", "io,stat,0"])
        stats_out, _, _ = _run(["tshark", "-r", filepath, "-q", "-z", "pkt_comment,igncase"])
        packet_count_out, _, _ = _run(["tshark", "-r", filepath, "-T", "fields", "-e", "frame.number"])
        packet_count = len(packet_count_out.strip().splitlines())
        return {
            "file": filepath,
            "packet_count": packet_count,
            "stats_summary": stdout[:800] if stdout else "no stats",
        }
    return {"error": "tshark not installed", "file": filepath}

def detect_anomaly(mac: str, threshold: int = 100) -> dict[str, Any]:
    """Detect anomalous traffic behavior for a specific device.
    Args:
        mac: Device MAC address to analyze
        threshold: Packet count threshold above which to flag as anomalous
    """
    try:
        with urllib.request.urlopen(f"{EVENT_BRIDGE}/logs?limit=100", timeout=5) as r:
            logs = json.loads(r.read())
        mac_logs = [l for l in logs if mac.lower() in l.get("message", "").lower()]
        count = len(mac_logs)
        anomalous = count > threshold
        return {
            "mac": mac,
            "log_mentions": count,
            "threshold": threshold,
            "anomalous": anomalous,
            "severity": "HIGH" if count > threshold * 2 else ("MEDIUM" if anomalous else "LOW"),
        }
    except Exception as e:
        return {"mac": mac, "error": str(e)}

def get_traffic_stats() -> dict[str, Any]:
    """Get live traffic statistics from the system.
    """
    if shutil.which("ss"):
        stdout, _, _ = _run(["ss", "-s"])
        return {"tool": "ss", "summary": stdout[:600]}
    if shutil.which("netstat"):
        stdout, _, _ = _run(["netstat", "-s"])
        return {"tool": "netstat", "summary": stdout[:600]}
    return {"error": "no traffic stats tool available"}

def report_anomaly(mac: str, description: str, severity: str = "MEDIUM") -> dict[str, Any]:
    """Report a detected traffic anomaly to the event bridge.
    Args:
        mac: MAC address of anomalous device
        description: Description of the anomaly
        severity: LOW | MEDIUM | HIGH | CRITICAL
    """
    payload = json.dumps({
        "agent_id": "traffic_analysis",
        "severity": severity.upper(),
        "description": description,
        "target": mac,
        "action_taken": "anomaly logged",
    }).encode()
    try:
        req = urllib.request.Request(
            f"{EVENT_BRIDGE}/threat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read())
    except Exception as e:
        return {"error": str(e)}
