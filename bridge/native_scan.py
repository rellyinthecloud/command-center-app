"""Native BLE/WiFi scan executors — no LLM agent in path."""
from __future__ import annotations

import asyncio
import importlib.util
import shutil
import subprocess
from typing import Any, Callable, Awaitable


try:
    from mac_vendor_lookup import MacLookup as _MacLookup
    _OUI = _MacLookup()
except Exception:
    _OUI = None


def _oui_lookup(mac: str) -> str:
    first = int(mac.split(":")[0], 16)
    if first & 0x02:
        return "BLE Private (Randomized)"
    if _OUI is None:
        return "Unknown"
    try:
        return _OUI.lookup(mac)
    except Exception:
        return "Unknown"


def _run_ble_discovery_sync(duration: int) -> list[dict[str, Any]]:
    """Blocking BlueZ D-Bus discovery. Run via run_in_executor."""
    import dbus
    import dbus.mainloop.glib
    from gi.repository import GLib

    dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
    bus = dbus.SystemBus()
    manager = dbus.Interface(
        bus.get_object("org.bluez", "/"),
        "org.freedesktop.DBus.ObjectManager",
    )
    objs = manager.GetManagedObjects()
    adapter_path = next((p for p, i in objs.items() if "org.bluez.Adapter1" in i), None)
    if not adapter_path:
        return []

    adapter = dbus.Interface(
        bus.get_object("org.bluez", adapter_path), "org.bluez.Adapter1"
    )
    rssi_map: dict[str, int] = {}

    def _on_prop(iface: str, changed: dict, _inv: list, path: str | None = None) -> None:
        if iface == "org.bluez.Device1" and "RSSI" in changed and path:
            rssi_map[path] = int(changed["RSSI"])

    bus.add_signal_receiver(
        _on_prop,
        signal_name="PropertiesChanged",
        dbus_interface="org.freedesktop.DBus.Properties",
        path_keyword="path",
    )

    loop = GLib.MainLoop()
    try:
        adapter.StartDiscovery()
        GLib.timeout_add_seconds(duration, loop.quit)
        loop.run()
    finally:
        try:
            adapter.StopDiscovery()
        except Exception:
            pass

    result: list[dict[str, Any]] = []
    for path, ifaces in manager.GetManagedObjects().items():
        if "org.bluez.Device1" not in ifaces:
            continue
        d = ifaces["org.bluez.Device1"]
        mac = str(d.get("Address", "")).upper()
        if not mac:
            continue
        name = str(d.get("Name", "Unknown"))
        rssi = rssi_map.get(path, int(d.get("RSSI", 0)))
        manufacturer = _oui_lookup(mac)
        tags = ["ble"]
        if manufacturer == "BLE Private (Randomized)":
            tags.append("randomized_mac")
        result.append({
            "mac": mac, "name": name, "rssi": rssi,
            "manufacturer": manufacturer, "protocol": "ble", "tags": tags,
        })
    return result


def _run_wifi_scan_sync(interface: str) -> list[dict[str, Any]]:
    """Blocking iw scan. Run via run_in_executor."""
    if not shutil.which("iw"):
        return []
    try:
        r = subprocess.run(
            ["sudo", "iw", "dev", interface, "scan"],
            capture_output=True, text=True, timeout=30,
        )
        raw = r.stdout
    except Exception:
        return []

    networks: list[dict[str, Any]] = []
    current: dict[str, Any] = {}
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith("BSS "):
            if current.get("bssid"):
                networks.append(current)
            bssid = line.split()[1].split("(")[0].strip().upper()
            current = {"bssid": bssid, "ssid": "", "signal_dbm": 0, "channel": 0, "encryption": "open"}
        elif "SSID:" in line:
            current["ssid"] = line.split("SSID:", 1)[-1].strip()
        elif "signal:" in line:
            try:
                current["signal_dbm"] = int(float(line.split("signal:", 1)[-1].split()[0]))
            except Exception:
                pass
        elif "DS Parameter set: channel" in line:
            try:
                current["channel"] = int(line.strip().split()[-1])
            except Exception:
                pass
        elif "RSN:" in line:
            current["encryption"] = "WPA2"
        elif "WPA:" in line and current.get("encryption") != "WPA2":
            current["encryption"] = "WPA"
    if current.get("bssid"):
        networks.append(current)

    result: list[dict[str, Any]] = []
    for net in networks:
        bssid = net.get("bssid", "")
        if not bssid:
            continue
        result.append({
            "mac": bssid,
            "name": net.get("ssid") or bssid,
            "protocol": "wifi",
            "rssi": net.get("signal_dbm", 0),
            "manufacturer": _oui_lookup(bssid),
            "tags": ["wifi", net.get("encryption", "open")],
        })
    return result


async def run_ble_scan(
    duration: int,
    on_device: Callable[[dict[str, Any]], Awaitable[None]],
    on_log: Callable[[str, str], Awaitable[None]],
) -> int:
    if importlib.util.find_spec("dbus") is None:
        await on_log("dbus-python not available", "error")
        return 0
    try:
        devices = await asyncio.get_event_loop().run_in_executor(
            None, _run_ble_discovery_sync, duration
        )
        for dev in devices:
            await on_device(dev)
        rssi_count = sum(1 for d in devices if d["rssi"] != 0)
        await on_log(f"[BLE] {len(devices)} devices, {rssi_count} with live RSSI", "info")
        return len(devices)
    except Exception as e:
        await on_log(f"[BLE] Error: {e}", "error")
        return 0


async def run_wifi_scan(
    interface: str,
    on_device: Callable[[dict[str, Any]], Awaitable[None]],
    on_log: Callable[[str, str], Awaitable[None]],
) -> int:
    try:
        networks = await asyncio.get_event_loop().run_in_executor(
            None, _run_wifi_scan_sync, interface
        )
        for net in networks:
            await on_device(net)
        await on_log(f"[WIFI] {len(networks)} networks on {interface}", "info")
        return len(networks)
    except Exception as e:
        await on_log(f"[WIFI] Error: {e}", "error")
        return 0
