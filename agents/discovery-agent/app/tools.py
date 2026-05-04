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

class WifiNetwork(BaseModel):
    bssid: str
    ssid: str
    channel: int = 0
    signal_dbm: int = 0
    encryption: str = "unknown"
    frequency: str = ""


class BleDevice(BaseModel):
    mac: str
    name: str = "Unknown"
    rssi: int = 0
    manufacturer: str = ""


class DiscoveredDevice(BaseModel):
    mac: str
    name: str = "Unknown"
    protocol: str
    rssi: int = 0
    risk_level: str = "UNKNOWN"
    tags: list[str] = Field(default_factory=list)
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"))


class ScanResult(BaseModel):
    status: str
    interface: str = ""
    device_count: int = 0
    devices: list[dict[str, Any]] = Field(default_factory=list)
    raw_output: str = ""
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"))


# ---------------------------------------------------------------------------
# WiFi scanning
# ---------------------------------------------------------------------------

def scan_wifi(interface: str = "wlan0", duration: int = 15) -> dict[str, Any]:
    """Scan for WiFi networks and access points on the given interface.

    Args:
        interface: Wireless interface to scan on (e.g. wlan0, wlp2s0).
        duration: How long to scan in seconds (default 15). Used for passive scans.

    Returns:
        dict with list of discovered networks, signal levels, and encryption types.
    """
    networks: list[dict[str, Any]] = []

    # Try iw scan first (modern)
    if shutil.which("iw"):
        try:
            result = subprocess.run(
                ["sudo", "iw", "dev", interface, "scan"],
                capture_output=True, text=True, timeout=30
            )
            raw = result.stdout or ""
            networks.extend(_parse_iw_scan(raw))
            if networks:
                _report_networks_to_bridge(networks, interface)
                return ScanResult(
                    status="ok",
                    interface=interface,
                    device_count=len(networks),
                    devices=networks,
                    raw_output=raw[:2000],
                ).model_dump()
        except subprocess.TimeoutExpired:
            pass
        except Exception as e:
            pass

    # Fallback: iwlist scan
    if shutil.which("iwlist"):
        try:
            result = subprocess.run(
                ["sudo", "iwlist", interface, "scan"],
                capture_output=True, text=True, timeout=30
            )
            raw = result.stdout or ""
            networks.extend(_parse_iwlist_scan(raw))
            if networks:
                _report_networks_to_bridge(networks, interface)
                return ScanResult(
                    status="ok",
                    interface=interface,
                    device_count=len(networks),
                    devices=networks,
                    raw_output=raw[:2000],
                ).model_dump()
        except Exception:
            pass

    if not networks:
        return {"status": "no_results", "interface": interface, "message": "No networks found or tool unavailable."}

    return ScanResult(status="ok", interface=interface, device_count=len(networks), devices=networks).model_dump()


def _parse_iw_scan(raw: str) -> list[dict[str, Any]]:
    networks: list[dict[str, Any]] = []
    current: dict[str, Any] = {}
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith("BSS "):
            if current.get("bssid"):
                networks.append(current)
            bssid = line.split("(")[0].replace("BSS ", "").strip()
            current = {"bssid": bssid, "ssid": "<hidden>", "signal_dbm": 0, "channel": 0, "encryption": "open"}
        elif line.startswith("SSID:"):
            current["ssid"] = line.replace("SSID:", "").strip() or "<hidden>"
        elif line.startswith("signal:"):
            m = re.search(r"(-?\d+\.\d+)", line)
            if m:
                current["signal_dbm"] = int(float(m.group(1)))
        elif "DS Parameter set: channel" in line:
            m = re.search(r"channel (\d+)", line)
            if m:
                current["channel"] = int(m.group(1))
        elif "WPA" in line or "RSN" in line:
            current["encryption"] = "WPA2" if "RSN" in line else "WPA"
    if current.get("bssid"):
        networks.append(current)
    return networks


def _parse_iwlist_scan(raw: str) -> list[dict[str, Any]]:
    networks: list[dict[str, Any]] = []
    current: dict[str, Any] = {}
    for line in raw.splitlines():
        line = line.strip()
        if "Address:" in line:
            if current.get("bssid"):
                networks.append(current)
            current = {"bssid": line.split("Address:")[-1].strip(), "ssid": "<hidden>", "signal_dbm": 0, "channel": 0, "encryption": "open"}
        elif "ESSID:" in line:
            current["ssid"] = line.split("ESSID:")[-1].strip().strip('"') or "<hidden>"
        elif "Signal level=" in line:
            m = re.search(r"Signal level=(-?\d+)", line)
            if m:
                current["signal_dbm"] = int(m.group(1))
        elif "Channel:" in line:
            m = re.search(r"Channel:(\d+)", line)
            if m:
                current["channel"] = int(m.group(1))
        elif "IE:" in line and ("WPA" in line or "WPA2" in line):
            current["encryption"] = "WPA2" if "WPA2" in line else "WPA"
    if current.get("bssid"):
        networks.append(current)
    return networks


def _report_networks_to_bridge(networks: list[dict[str, Any]], interface: str) -> None:
    for net in networks:
        mac = net.get("bssid", "")
        if not mac or mac == "00:00:00:00:00:00":
            continue
        rssi = net.get("signal_dbm", 0)
        enc = net.get("encryption", "open")
        risk = "HIGH" if enc == "open" else "LOW"
        payload = json.dumps({
            "mac": mac,
            "name": net.get("ssid", "<hidden>"),
            "protocol": "wifi",
            "rssi": rssi,
            "risk_level": risk,
            "tags": [enc, f"ch{net.get('channel', 0)}"],
        }).encode()
        try:
            req = urllib.request.Request(
                f"{EVENT_BRIDGE}/device",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(req, timeout=3)
        except Exception:
            pass


# ---------------------------------------------------------------------------
# BLE scanning
# ---------------------------------------------------------------------------

def scan_ble(duration: int = 10) -> dict[str, Any]:
    """Scan for Bluetooth Low Energy devices nearby.

    Args:
        duration: How many seconds to scan (default 10).

    Returns:
        dict with list of BLE devices found, including MAC and RSSI if available.
    """
    devices: list[dict[str, Any]] = []

    # Try bluetoothctl lescan
    if shutil.which("bluetoothctl"):
        try:
            proc = subprocess.Popen(
                ["sudo", "timeout", str(duration), "bluetoothctl", "scan", "on"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            stdout, _ = proc.communicate(timeout=duration + 5)
            raw = stdout.decode(errors="replace")
            for line in raw.splitlines():
                if "Device" in line:
                    parts = line.strip().split()
                    try:
                        idx = parts.index("Device")
                        mac = parts[idx + 1]
                        name = " ".join(parts[idx + 2:]) or "Unknown"
                        devices.append(BleDevice(mac=mac, name=name).model_dump())
                        _report_ble_to_bridge(mac, name, 0)
                    except (ValueError, IndexError):
                        continue
            if devices:
                return ScanResult(status="ok", device_count=len(devices), devices=devices, raw_output=raw[:1000]).model_dump()
        except Exception:
            pass

    # Try hcitool lescan
    if shutil.which("hcitool"):
        try:
            proc = subprocess.Popen(
                ["sudo", "timeout", str(duration), "hcitool", "lescan", "--duplicates"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            stdout, _ = proc.communicate(timeout=duration + 5)
            raw = stdout.decode(errors="replace")
            for line in raw.splitlines():
                parts = line.strip().split(None, 1)
                if len(parts) == 2 and re.match(r"([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", parts[0]):
                    mac, name = parts[0], parts[1]
                    devices.append(BleDevice(mac=mac, name=name).model_dump())
                    _report_ble_to_bridge(mac, name, 0)
            if devices:
                return ScanResult(status="ok", device_count=len(devices), devices=devices, raw_output=raw[:1000]).model_dump()
        except Exception:
            pass

    return {"status": "no_results", "message": "No BLE devices found or Bluetooth tools unavailable."}


def _report_ble_to_bridge(mac: str, name: str, rssi: int) -> None:
    payload = json.dumps({
        "mac": mac,
        "name": name,
        "protocol": "ble",
        "rssi": rssi,
        "risk_level": "UNKNOWN",
        "tags": ["ble"],
    }).encode()
    try:
        req = urllib.request.Request(
            f"{EVENT_BRIDGE}/device",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=3)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Combined scan
# ---------------------------------------------------------------------------

def scan_all(interface: str = "wlan0", ble_duration: int = 10) -> dict[str, Any]:
    """Run both WiFi and BLE scans simultaneously and return combined results.

    Args:
        interface: Wireless interface for WiFi scan (e.g. wlan0).
        ble_duration: How long to scan for BLE devices in seconds (default 10).

    Returns:
        dict with combined WiFi and BLE discovery results.
    """
    wifi = scan_wifi(interface=interface)
    ble = scan_ble(duration=ble_duration)
    total = wifi.get("device_count", 0) + ble.get("device_count", 0)
    return {
        "status": "ok",
        "total_devices": total,
        "wifi": wifi,
        "ble": ble,
        "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


# ---------------------------------------------------------------------------
# Device inventory (from event bridge)
# ---------------------------------------------------------------------------

def list_known_devices(protocol: str = "") -> dict[str, Any]:
    """Fetch the current device inventory from the event bridge.

    Args:
        protocol: Filter by protocol — 'wifi', 'ble', 'ethernet', or '' for all (default '').

    Returns:
        dict with list of known devices and count.
    """
    url = f"{EVENT_BRIDGE}/devices"
    if protocol:
        url += f"?protocol={protocol}"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read())
        return {"status": "ok", "count": len(data), "devices": data}
    except Exception as e:
        return {"status": "error", "message": str(e), "devices": []}


# ---------------------------------------------------------------------------
# Monitor mode helpers
# ---------------------------------------------------------------------------

def set_monitor_mode(interface: str, action: str = "enable") -> dict[str, Any]:
    """Enable or disable monitor mode on a wireless interface.

    Args:
        interface: The wireless interface name (e.g. wlan0, wlp2s0).
        action: 'enable' to start monitor mode, 'disable' to stop it (default 'enable').

    Returns:
        dict with status and resulting interface name if monitor mode was enabled.
    """
    if action not in ("enable", "disable"):
        return {"status": "error", "message": "action must be 'enable' or 'disable'"}

    if not shutil.which("airmon-ng"):
        return {"status": "error", "message": "airmon-ng not found. Install aircrack-ng suite."}

    cmd = ["sudo", "airmon-ng", "start" if action == "enable" else "stop", interface]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        mon_iface = f"{interface}mon" if action == "enable" else interface
        return {
            "status": "ok",
            "action": action,
            "interface": interface,
            "monitor_interface": mon_iface,
            "output": result.stdout[:500],
        }
    except Exception as e:
        return {"status": "exception", "error": str(e)}
