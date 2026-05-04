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

def _run(cmd: list[str], timeout: int = 20) -> tuple[str, str, int]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout, r.stderr, r.returncode
    except subprocess.TimeoutExpired:
        return "", "timeout", 124
    except FileNotFoundError:
        return "", f"not found: {cmd[0]}", 127

def ble_scan(duration: int = 10) -> dict[str, Any]:
    """Active BLE scan to discover nearby devices.
    Args:
        duration: Scan duration in seconds
    """
    if shutil.which("hcitool"):
        stdout, _, _ = _run(["hcitool", "lescan", "--duplicates"], timeout=duration + 2)
        devices = []
        for line in stdout.splitlines():
            parts = line.strip().split()
            if len(parts) >= 2 and ":" in parts[0]:
                devices.append({"mac": parts[0], "name": " ".join(parts[1:])})
        return {"devices": devices, "count": len(devices), "duration": duration}
    if shutil.which("bluetoothctl"):
        stdout, _, _ = _run(["bluetoothctl", "scan", "on"], timeout=duration)
        return {"raw": stdout[:500], "duration": duration}
    return {"error": "hcitool/bluetoothctl not found", "devices": []}

def connect_and_probe(mac: str) -> dict[str, Any]:
    """Connect to a BLE device and enumerate its GATT services/characteristics.
    Args:
        mac: BLE device MAC address
    """
    if shutil.which("gatttool"):
        stdout, _, rc = _run(["gatttool", "-b", mac, "--primary"], timeout=15)
        chars_out, _, _ = _run(["gatttool", "-b", mac, "--char-read", "--handle", "0x0001"], timeout=10)
        return {"mac": mac, "services": stdout[:600], "char_sample": chars_out[:300], "connected": rc == 0}
    return {"mac": mac, "error": "gatttool not installed", "connected": False}

def fuzz_characteristics(mac: str, service_uuid: str = "") -> dict[str, Any]:
    """Fuzz GATT characteristics by writing unexpected values.
    Args:
        mac: BLE device MAC address
        service_uuid: Target service UUID (optional — fuzzes all if empty)
    """
    if not shutil.which("gatttool"):
        return {"mac": mac, "error": "gatttool not installed", "status": "skipped"}
    fuzz_values = ["00", "ff", "ffff", "00000000", "414141414141"]
    results = []
    for val in fuzz_values:
        out, _, rc = _run(["gatttool", "-b", mac, "--char-write", "--handle", "0x0002", "--value", val], timeout=5)
        results.append({"value": val, "rc": rc, "response": out[:100]})
    return {"mac": mac, "service_uuid": service_uuid, "fuzz_results": results, "count": len(results)}

def advertisement_inject(payload_hex: str) -> dict[str, Any]:
    """Inject a custom BLE advertisement payload.
    Args:
        payload_hex: Hex-encoded advertisement payload (e.g. 0201060303aafe)
    """
    if shutil.which("hciconfig") and shutil.which("hcitool"):
        _, _, rc1 = _run(["hciconfig", "hci0", "leadv", "3"])
        out, err, rc2 = _run(["hcitool", "-i", "hci0", "cmd", "0x08", "0x0008"] + [payload_hex[i:i+2] for i in range(0, min(len(payload_hex), 62), 2)])
        return {"payload": payload_hex, "status": "injected" if rc2 == 0 else "failed", "error": err[:200] if rc2 != 0 else ""}
    return {"error": "hciconfig/hcitool not found", "payload": payload_hex, "status": "skipped"}

def spoof_device(mac: str, name: str) -> dict[str, Any]:
    """Spoof a BLE device identity (MAC + advertisement name).
    Args:
        mac: MAC address to spoof
        name: Advertised device name to impersonate
    """
    if shutil.which("hciconfig"):
        _, _, rc = _run(["hciconfig", "hci0", "name", name])
        return {"target_mac": mac, "spoofed_name": name, "status": "set" if rc == 0 else "failed", "note": "MAC spoofing requires root + hcitool"}
    return {"error": "hciconfig not found", "target_mac": mac, "status": "skipped"}
