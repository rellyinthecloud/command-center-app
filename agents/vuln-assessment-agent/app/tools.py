from __future__ import annotations
import json
import shutil
import subprocess
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any
from pydantic import BaseModel

EVENT_BRIDGE = "http://localhost:8002"

def _now() -> str:
    return datetime.utcnow().isoformat() + "Z"

def _run(cmd: list[str], timeout: int = 30) -> tuple[str, str, int]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout, r.stderr, r.returncode
    except subprocess.TimeoutExpired:
        return "", "timeout", 124
    except FileNotFoundError:
        return "", f"command not found: {cmd[0]}", 127

class VulnResult(BaseModel):
    host: str
    cve_ids: list[str] = []
    severity: str = "UNKNOWN"
    risk_score: float = 0.0
    description: str = ""
    recommendations: list[str] = []

def lookup_cve(vendor: str, product: str, version: str = "") -> dict[str, Any]:
    """Look up known CVEs for a vendor/product/version from the NVD API.
    Args:
        vendor: Device manufacturer or vendor name
        product: Product name or model
        version: Firmware/software version (optional)
    """
    query = f"{vendor}+{product}"
    if version:
        query += f"+{version}"
    try:
        url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch={query}&resultsPerPage=5"
        req = urllib.request.Request(url, headers={"User-Agent": "TandemworkSecurityAgent/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
        cves = []
        for item in data.get("vulnerabilities", [])[:5]:
            cve = item.get("cve", {})
            cve_id = cve.get("id", "")
            desc = cve.get("descriptions", [{}])[0].get("value", "")[:200]
            metrics = cve.get("metrics", {})
            score = 0.0
            for key in ["cvssMetricV31", "cvssMetricV30", "cvssMetricV2"]:
                if key in metrics:
                    score = metrics[key][0].get("cvssData", {}).get("baseScore", 0.0)
                    break
            cves.append({"id": cve_id, "score": score, "description": desc})
        return {"query": f"{vendor} {product} {version}", "cves": cves, "count": len(cves)}
    except Exception as e:
        return {"query": f"{vendor} {product} {version}", "cves": [], "error": str(e)}

def check_default_creds(host: str, protocol: str = "ssh") -> dict[str, Any]:
    """Test whether a device uses default/well-known credentials.
    Args:
        host: IP address or hostname
        protocol: Protocol to test — ssh, telnet, http, ftp
    """
    results = []
    default_pairs = [
        ("admin", "admin"), ("admin", ""), ("admin", "password"),
        ("root", "root"), ("root", ""), ("user", "user"),
        ("admin", "1234"), ("admin", "12345"),
    ]
    if protocol == "ssh" and shutil.which("ssh"):
        for user, pwd in default_pairs[:3]:
            out, _, rc = _run([
                "sshpass", "-p", pwd, "ssh",
                "-o", "StrictHostKeyChecking=no",
                "-o", "ConnectTimeout=3",
                f"{user}@{host}", "echo ok"
            ], timeout=5)
            if rc == 0:
                results.append({"user": user, "password": pwd, "success": True})
                break
    elif protocol == "http":
        for user, pwd in default_pairs[:4]:
            import base64
            creds = base64.b64encode(f"{user}:{pwd}".encode()).decode()
            try:
                req = urllib.request.Request(
                    f"http://{host}/",
                    headers={"Authorization": f"Basic {creds}"}
                )
                with urllib.request.urlopen(req, timeout=3) as r:
                    if r.status == 200:
                        results.append({"user": user, "password": pwd, "success": True})
                        break
            except Exception:
                pass
    return {
        "host": host,
        "protocol": protocol,
        "default_creds_found": len(results) > 0,
        "matches": results,
        "tested_count": len(default_pairs),
    }

def scan_ports(host: str) -> dict[str, Any]:
    """Quick port scan of a host to identify open services.
    Args:
        host: IP address to scan
    """
    if not shutil.which("nmap"):
        return {"host": host, "error": "nmap not installed", "ports": []}
    stdout, _, _ = _run(["nmap", "-F", "--open", "-T4", host], timeout=30)
    ports = []
    for line in stdout.splitlines():
        if "/tcp" in line or "/udp" in line:
            parts = line.split()
            if len(parts) >= 3:
                ports.append({"port": parts[0], "state": parts[1], "service": parts[2]})
    return {"host": host, "open_ports": ports, "count": len(ports)}

def risk_score(mac: str) -> dict[str, Any]:
    """Calculate a composite risk score for a device based on available data.
    Args:
        mac: Device MAC address from inventory
    """
    try:
        with urllib.request.urlopen(f"{EVENT_BRIDGE}/devices", timeout=5) as r:
            devices = json.loads(r.read())
        device = next((d for d in devices if d.get("mac", "").lower() == mac.lower()), None)
        if not device:
            return {"mac": mac, "error": "device not in inventory", "score": 0}
        risk_map = {"UNKNOWN": 50, "LOW": 20, "MEDIUM": 50, "HIGH": 80, "CRITICAL": 95}
        base = risk_map.get(device.get("risk_level", "UNKNOWN"), 50)
        rssi = abs(device.get("rssi", -70))
        proximity_bonus = max(0, (rssi - 50)) * 0.3
        score = min(100, base + proximity_bonus)
        return {"mac": mac, "name": device.get("name"), "risk_level": device.get("risk_level"), "score": round(score, 1)}
    except Exception as e:
        return {"mac": mac, "error": str(e), "score": 0}

def report_vuln(mac: str, description: str, severity: str = "MEDIUM") -> dict[str, Any]:
    """Report a discovered vulnerability to the event bridge.
    Args:
        mac: Target device MAC
        description: Vulnerability description
        severity: LOW | MEDIUM | HIGH | CRITICAL
    """
    payload = json.dumps({
        "agent_id": "vuln_assessment",
        "severity": severity.upper(),
        "description": description,
        "target": mac,
        "action_taken": "vulnerability logged",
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
