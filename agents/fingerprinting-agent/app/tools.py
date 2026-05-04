from __future__ import annotations
import json
import re
import shutil
import subprocess
from datetime import datetime
from typing import Any
from pydantic import BaseModel

EVENT_BRIDGE = "http://localhost:8002"

class FingerprintResult(BaseModel):
    mac: str
    manufacturer: str = "Unknown"
    device_type: str = "Unknown"
    protocols: list[str] = []
    services: list[str] = []
    risk_indicators: list[str] = []
    confidence: float = 0.0

def _now() -> str:
    return datetime.utcnow().isoformat() + "Z"

def _run(cmd: list[str], timeout: int = 15) -> tuple[str, str, int]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout, r.stderr, r.returncode
    except subprocess.TimeoutExpired:
        return "", "timeout", 124
    except FileNotFoundError:
        return "", f"command not found: {cmd[0]}", 127

def lookup_oui(mac: str) -> dict[str, Any]:
    """Look up the manufacturer for a MAC address via OUI database.
    Args:
        mac: MAC address in any common format (aa:bb:cc:dd:ee:ff or AA-BB-CC-DD-EE-FF)
    """
    mac_clean = re.sub(r"[^0-9a-fA-F]", "", mac).upper()
    oui = mac_clean[:6]
    # Try manuf file first
    for path in ["/usr/share/wireshark/manuf", "/usr/share/nmap/nmap-mac-prefixes"]:
        if shutil.which("grep"):
            stdout, _, rc = _run(["grep", "-i", oui, path])
            if rc == 0 and stdout.strip():
                parts = stdout.strip().split("\t", 2)
                manufacturer = parts[1].strip() if len(parts) > 1 else "Unknown"
                return {"mac": mac, "oui": oui, "manufacturer": manufacturer}
    return {"mac": mac, "oui": oui, "manufacturer": "Unknown (OUI DB not available)"}

def gatt_explore(mac: str) -> dict[str, Any]:
    """Explore GATT services and characteristics on a BLE device.
    Args:
        mac: BLE device MAC address
    """
    if not shutil.which("gatttool") and not shutil.which("bluetoothctl"):
        return {"mac": mac, "error": "gatttool/bluetoothctl not installed", "services": []}
    # Try gatttool primary services
    stdout, stderr, rc = _run(["gatttool", "-b", mac, "--primary"], timeout=10)
    services = []
    for line in stdout.splitlines():
        if "uuid" in line.lower():
            m = re.search(r"uuid: ([0-9a-f-]+)", line, re.I)
            if m:
                services.append(m.group(1))
    return {"mac": mac, "services": services, "raw": stdout[:500] if stdout else stderr[:200]}

def behavioral_profile(mac: str) -> dict[str, Any]:
    """Analyze recent connection and traffic patterns for a device.
    Args:
        mac: Device MAC address
    """
    # Check arp cache for recent activity
    stdout, _, _ = _run(["arp", "-n"])
    is_in_arp = mac.lower() in stdout.lower()
    # Check if device has active connections
    stdout2, _, _ = _run(["netstat", "-an"])
    return {
        "mac": mac,
        "in_arp_cache": is_in_arp,
        "profile": {
            "last_seen": _now(),
            "connection_count": stdout2.count(mac) if mac in stdout2 else 0,
        },
    }

def fingerprint_device(mac: str) -> dict[str, Any]:
    """Full fingerprint analysis: OUI + GATT + behavioral profile combined.
    Args:
        mac: Device MAC address
    """
    oui_data = lookup_oui(mac)
    gatt_data = gatt_explore(mac)
    behavioral = behavioral_profile(mac)
    result = FingerprintResult(
        mac=mac,
        manufacturer=oui_data.get("manufacturer", "Unknown"),
        protocols=["BLE"] if gatt_data.get("services") else [],
        services=gatt_data.get("services", []),
        risk_indicators=[] if oui_data.get("manufacturer") != "Unknown" else ["unknown_manufacturer"],
        confidence=0.8 if oui_data.get("manufacturer") != "Unknown" else 0.3,
    )
    return result.model_dump()

def get_device_info(mac: str) -> dict[str, Any]:
    """Get all available info about a device from the event bridge inventory.
    Args:
        mac: Device MAC address
    """
    import urllib.request, urllib.error
    try:
        with urllib.request.urlopen(f"{EVENT_BRIDGE}/devices", timeout=5) as r:
            devices = json.loads(r.read())
        for d in devices:
            if d.get("mac", "").lower() == mac.lower():
                return d
        return {"mac": mac, "error": "not found in inventory"}
    except Exception as e:
        return {"mac": mac, "error": str(e)}
