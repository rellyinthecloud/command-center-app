from __future__ import annotations

import subprocess
import shutil
import csv
import os
import re
import signal
import urllib.request
import urllib.error
from io import StringIO
from pathlib import Path
from typing import Any, Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class AgentStatus(BaseModel):
    agent_id: str
    name: str
    status: str
    port: int


class WifiNetwork(BaseModel):
    bssid: str
    ssid: str
    channel: int = 0
    privacy: str = ""
    power: int = 0
    beacons: int = 0
    data: int = 0


class WifiClient(BaseModel):
    station: str
    bssid: str
    power: int = 0
    frames: int = 0


class NmapHost(BaseModel):
    ip: str
    hostname: str = ""
    state: str = "unknown"
    open_ports: list[str] = Field(default_factory=list)


class ScanSummary(BaseModel):
    target: str
    tool: str
    hosts_found: int = 0
    networks_found: int = 0
    clients_found: int = 0
    findings: list[dict[str, Any]] = Field(default_factory=list)
    raw_output: str = ""
    status: str = "ok"


# ---------------------------------------------------------------------------
# Agent registry
# ---------------------------------------------------------------------------

AGENT_REGISTRY: dict[str, AgentStatus] = {
    "tooling": AgentStatus(agent_id="tooling", name="ToolingAgent", status="unknown", port=18081),
    "environment_manager": AgentStatus(agent_id="environment_manager", name="EnvironmentManagerAgent", status="unknown", port=18082),
    "command_center": AgentStatus(agent_id="command_center", name="CommandCenterAgent", status="unknown", port=18083),
    "security_orchestrator": AgentStatus(agent_id="security_orchestrator", name="SecurityOrchestrator", status="unknown", port=18084),
}

# Scan profile presets for nmap
NMAP_PROFILES: dict[str, list[str]] = {
    "ping":      ["-sn"],                                          # Host discovery only, no port scan
    "quick":     ["-T4", "-F", "--open"],                          # Top 100 ports, fast
    "stealth":   ["-sS", "-T2", "--open", "-Pn"],                  # SYN stealth, slower, no ping
    "service":   ["-sV", "-T4", "--open", "-Pn"],                  # Service/version detection
    "vuln":      ["-sV", "--script=vuln", "-T4", "--open", "-Pn"], # Vulnerability scripts
    "full":      ["-sS", "-sV", "-O", "-T3", "-p-", "--open"],     # Full port range + OS detect
    "udp":       ["-sU", "-T4", "--top-ports=100", "--open"],      # Top 100 UDP ports
    "iot":       ["-sV", "-T4", "--open", "-Pn",                   # IoT/embedded device profile
                  "--script=banner,http-title,telnet-ntlm-info"],
}


# ---------------------------------------------------------------------------
# Wireless interface utilities
# ---------------------------------------------------------------------------

def get_wireless_interfaces() -> dict[str, Any]:
    """List all wireless interfaces and their current mode (managed/monitor).

    Returns:
        dict with interfaces list, each having name, status, mode fields.
    """
    try:
        result = subprocess.run(
            ["ip", "-o", "link", "show"],
            capture_output=True, text=True
        )
        interfaces = []
        for line in result.stdout.splitlines():
            parts = line.split(": ")
            if len(parts) < 2:
                continue
            name = parts[1].strip().split("@")[0]
            if not any(prefix in name for prefix in ("wlan", "wlp", "wlx", "mon")):
                continue
            status = "up" if "UP" in line else "down"
            mode = "monitor" if "mon" in name else "managed"
            interfaces.append({"name": name, "status": status, "mode": mode})
        return {"status": "ok", "interfaces": interfaces, "count": len(interfaces)}
    except Exception as e:
        return {"status": "error", "error": str(e), "interfaces": []}


def kill_interfering_processes() -> dict[str, Any]:
    """Kill processes that interfere with monitor mode (NetworkManager, wpa_supplicant).

    Must be called before set_monitor_mode(action='enable') for airmon-ng to work.

    Returns:
        dict with killed processes list and status.
    """
    if not shutil.which("airmon-ng"):
        return {"status": "error", "message": "airmon-ng not installed. Run: sudo apt install aircrack-ng"}
    try:
        result = subprocess.run(
            ["sudo", "airmon-ng", "check", "kill"],
            capture_output=True, text=True, timeout=30
        )
        # Parse which processes were killed
        killed = []
        for line in result.stdout.splitlines():
            m = re.match(r"\s*(\d+)\s+(\S+)", line)
            if m:
                killed.append({"pid": m.group(1), "process": m.group(2)})
        return {
            "status": "success",
            "killed": killed,
            "output": result.stdout.strip(),
        }
    except Exception as e:
        return {"status": "exception", "error": str(e)}


def set_monitor_mode(interface: str, action: str = "enable", kill_interfering: bool = True) -> dict[str, str]:
    """Enable or disable monitor mode on a wireless interface.

    Args:
        interface: Wireless interface name (e.g. wlan0, wlp3s0).
        action: 'enable' to enter monitor mode, 'disable' to return to managed mode.
        kill_interfering: If True (default), kill NetworkManager/wpa_supplicant first.

    Returns:
        dict with status, monitor_interface name, and output.
    """
    if not shutil.which("airmon-ng"):
        return {"status": "error", "message": "airmon-ng not installed. Run: sudo apt install aircrack-ng"}
    try:
        if action == "enable":
            if kill_interfering:
                subprocess.run(
                    ["sudo", "airmon-ng", "check", "kill"],
                    capture_output=True, text=True, timeout=30
                )
            result = subprocess.run(
                ["sudo", "airmon-ng", "start", interface],
                capture_output=True, text=True, timeout=30
            )
            # Determine actual monitor interface name from output
            mon_iface = f"{interface}mon"
            for line in result.stdout.splitlines():
                m = re.search(r"(wlan\w+mon|mon\d+)", line)
                if m:
                    mon_iface = m.group(1)
                    break
            return {
                "status": "success",
                "monitor_interface": mon_iface,
                "original_interface": interface,
                "output": result.stdout.strip(),
            }
        elif action == "disable":
            mon_iface = f"{interface}mon" if not interface.endswith("mon") else interface
            result = subprocess.run(
                ["sudo", "airmon-ng", "stop", mon_iface],
                capture_output=True, text=True, timeout=30
            )
            # Restore NetworkManager
            subprocess.run(["sudo", "systemctl", "start", "NetworkManager"], capture_output=True)
            return {
                "status": "success",
                "interface": interface,
                "output": result.stdout.strip(),
                "note": "NetworkManager restarted.",
            }
        else:
            return {"status": "error", "message": f"Unknown action '{action}'. Valid: enable, disable"}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Wi-Fi scanning
# ---------------------------------------------------------------------------

def run_airodump(
    interface: str,
    duration_secs: int = 20,
    channel: int = 0,
    band: str = "bg",
    output_prefix: str = "/tmp/airodump_out",
) -> dict[str, Any]:
    """Capture Wi-Fi beacons and probe requests using airodump-ng, then parse results.

    The interface must already be in monitor mode (use set_monitor_mode first).

    Args:
        interface: Monitor mode interface name (e.g. wlan0mon).
        duration_secs: Capture duration in seconds (default 20).
        channel: Lock to a specific channel (0 = hop all channels).
        band: Frequency band to scan: 'bg' (2.4GHz), 'a' (5GHz), 'abg' (both).
        output_prefix: Path prefix for CSV/PCAP output files.

    Returns:
        dict with networks, clients, and file paths.
    """
    if not shutil.which("airodump-ng"):
        return {"status": "error", "message": "airodump-ng not installed. Run: sudo apt install aircrack-ng"}

    cmd = [
        "sudo", "airodump-ng",
        "--output-format", "csv",
        "--write", output_prefix,
        "--band", band,
    ]
    if channel > 0:
        cmd.extend(["--channel", str(channel)])
    cmd.append(interface)

    import signal as _signal

    try:
        # Use Popen so we can send SIGTERM (lets airodump flush CSV), not SIGKILL
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            proc.wait(timeout=duration_secs)
        except subprocess.TimeoutExpired:
            proc.send_signal(_signal.SIGTERM)
            proc.wait(timeout=5)
    except Exception as e:
        return {"status": "exception", "error": str(e)}

    return _parse_airodump_csv(f"{output_prefix}-01.csv", duration_secs)


def parse_airodump_results(csv_path: str = "/tmp/airodump_out-01.csv") -> dict[str, Any]:
    """Parse an existing airodump-ng CSV file and return structured network/client data.

    Args:
        csv_path: Path to the airodump CSV file (default: /tmp/airodump_out-01.csv).

    Returns:
        dict with networks list, clients list, and counts.
    """
    return _parse_airodump_csv(csv_path, duration_secs=0)


def _parse_airodump_csv(csv_path: str, duration_secs: int) -> dict[str, Any]:
    path = Path(csv_path)
    if not path.exists():
        return {
            "status": "no_output",
            "message": f"No CSV at {csv_path}. Interface may not be in monitor mode.",
            "networks": [], "clients": [],
        }

    content = path.read_text(errors="replace")
    # airodump CSV has two sections separated by a blank line
    sections = re.split(r"\n\s*\n", content, maxsplit=1)
    networks: list[dict] = []
    clients: list[dict] = []

    if sections:
        reader = csv.DictReader(StringIO(sections[0]))
        for row in reader:
            try:
                bssid = (row.get(" BSSID") or row.get("BSSID") or "").strip()
                if not bssid or bssid == "BSSID":
                    continue
                ssid = (row.get(" ESSID") or row.get("ESSID") or "").strip()
                chan_raw = (row.get(" channel") or row.get("channel") or "0").strip()
                chan = int(chan_raw) if chan_raw.lstrip("-").isdigit() else 0
                power_raw = (row.get(" Power") or row.get("Power") or "0").strip()
                power = int(power_raw) if power_raw.lstrip("-").isdigit() else 0
                networks.append(WifiNetwork(
                    bssid=bssid,
                    ssid=ssid or "<hidden>",
                    channel=chan,
                    privacy=(row.get(" Privacy") or "").strip(),
                    power=power,
                    beacons=int((row.get(" Beacons") or "0").strip() or "0"),
                ).model_dump())
            except Exception:
                continue

    if len(sections) > 1:
        reader2 = csv.DictReader(StringIO(sections[1]))
        for row in reader2:
            try:
                station = (row.get(" Station MAC") or row.get("Station MAC") or "").strip()
                if not station or station == "Station MAC":
                    continue
                assoc = (row.get(" BSSID") or row.get("BSSID") or "").strip()
                power_raw = (row.get(" Power") or row.get("Power") or "0").strip()
                power = int(power_raw) if power_raw.lstrip("-").isdigit() else 0
                clients.append(WifiClient(
                    station=station,
                    bssid=assoc,
                    power=power,
                    frames=int((row.get(" # packets") or "0").strip() or "0"),
                ).model_dump())
            except Exception:
                continue

    return {
        "status": "ok",
        "captured_secs": duration_secs,
        "csv_path": csv_path,
        "networks": networks,
        "clients": clients,
        "network_count": len(networks),
        "client_count": len(clients),
    }


# ---------------------------------------------------------------------------
# Network scanning (nmap)
# ---------------------------------------------------------------------------

def run_nmap_scan(
    target: str,
    profile: str = "quick",
    extra_args: str = "",
    timeout_secs: int = 180,
) -> dict[str, Any]:
    """Run an nmap scan using a named profile or custom args.

    Profiles: ping, quick, stealth, service (default), vuln, full, udp, iot.

    Args:
        target: IP, hostname, or CIDR (e.g. 192.168.1.1, 10.0.0.0/24).
        profile: Scan profile name. Default 'service' (-sV -T4 --open -Pn).
        extra_args: Additional nmap flags appended after the profile (e.g. '-p 22,80,443').
        timeout_secs: Max seconds before aborting (default 180).

    Returns:
        dict with status, parsed hosts, open ports, and raw output.
    """
    if not shutil.which("nmap"):
        return {"status": "error", "message": "nmap not installed. Run: sudo apt install nmap"}

    if profile not in NMAP_PROFILES:
        valid = list(NMAP_PROFILES.keys())
        return {"status": "error", "message": f"Unknown profile '{profile}'. Valid: {valid}"}

    # stealth/full/udp profiles need raw sockets (root). Others work without.
    needs_root = profile in ("stealth", "full", "udp")
    prefix = ["sudo"] if needs_root else []
    cmd = prefix + ["nmap"] + NMAP_PROFILES[profile]
    if extra_args:
        cmd.extend(extra_args.split())
    cmd.append(target)

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_secs)
        hosts = _parse_nmap_output(result.stdout)
        return ScanSummary(
            target=target,
            tool=f"nmap:{profile}",
            hosts_found=len(hosts),
            findings=[h.model_dump() for h in hosts],
            raw_output=result.stdout[-3000:],
            status="success" if result.returncode == 0 else "error",
        ).model_dump()
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "target": target, "message": f"nmap timed out after {timeout_secs}s"}
    except Exception as e:
        return {"status": "exception", "error": str(e)}


def _parse_nmap_output(output: str) -> list[NmapHost]:
    hosts: list[NmapHost] = []
    current_ip = ""
    current_host = ""
    current_ports: list[str] = []
    current_state = "unknown"

    for line in output.splitlines():
        # Nmap report line: "Nmap scan report for hostname (1.2.3.4)"
        m = re.match(r"Nmap scan report for (\S+?)(?:\s+\(([^)]+)\))?$", line)
        if m:
            if current_ip:
                hosts.append(NmapHost(ip=current_ip, hostname=current_host, state=current_state, open_ports=current_ports))
            current_host = m.group(1)
            current_ip = m.group(2) or m.group(1)
            current_ports = []
            current_state = "unknown"
            continue
        if "Host is up" in line:
            current_state = "up"
        # Open port line: "80/tcp   open  http"
        m2 = re.match(r"\s*(\d+/\w+)\s+open\s+(\S+)", line)
        if m2:
            current_ports.append(f"{m2.group(1)} ({m2.group(2)})")

    if current_ip:
        hosts.append(NmapHost(ip=current_ip, hostname=current_host, state=current_state, open_ports=current_ports))

    return hosts


# ---------------------------------------------------------------------------
# Bettercap
# ---------------------------------------------------------------------------

# Preset caplet snippets for different bettercap modes
BETTERCAP_PRESETS: dict[str, str] = {
    "net":   "net.probe on; sleep 15; net.show; quit",
    "arp":   "arp.spoof off; net.probe on; sleep 15; net.show; quit",
    "wifi":  "wifi.recon on; sleep 20; wifi.show; quit",
    "ble":   "ble.recon on; sleep 30; ble.show; quit",
    "recon": "net.probe on; wifi.recon on; ble.recon on; sleep 30; net.show; wifi.show; ble.show; quit",
}


def run_bettercap_scan(
    interface: str,
    preset: str = "net",
    timeout_secs: int = 60,
) -> dict[str, Any]:
    """Run a bettercap scan using a named preset.

    Presets: net (default), arp, wifi, ble, recon (all).

    Args:
        interface: Network or wireless interface to scan on.
        preset: Scan preset name. 'ble' requires adapter in managed mode.
        timeout_secs: Max seconds before aborting (default 60).

    Returns:
        dict with status and output.
    """
    if not shutil.which("bettercap"):
        return {"status": "error", "message": "bettercap not installed. Run: sudo apt install bettercap"}

    if preset not in BETTERCAP_PRESETS:
        valid = list(BETTERCAP_PRESETS.keys())
        return {"status": "error", "message": f"Unknown preset '{preset}'. Valid: {valid}"}

    caplet = BETTERCAP_PRESETS[preset]
    cmd = ["sudo", "bettercap", "-iface", interface, "-eval", caplet]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_secs)
        output = (result.stdout + result.stderr)[-4000:]
        return {
            "status": "success" if result.returncode == 0 else "partial",
            "preset": preset,
            "interface": interface,
            "output": output,
        }
    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "preset": preset,
            "message": f"bettercap ran for {timeout_secs}s then was stopped.",
        }
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Packet capture (tshark)
# ---------------------------------------------------------------------------

def run_tshark_capture(
    interface: str,
    duration_secs: int = 15,
    capture_filter: str = "",
    display_filter: str = "",
    output_file: str = "/tmp/capture.pcapng",
) -> dict[str, Any]:
    """Capture packets with tshark (Wireshark CLI) and return a summary.

    Args:
        interface: Interface to capture on (can be monitor mode for Wi-Fi).
        duration_secs: Capture duration in seconds (default 15).
        capture_filter: BPF capture filter (e.g. 'tcp port 80', 'ether proto 0x0800').
        display_filter: Wireshark display filter applied to output (e.g. 'http', 'dns').
        output_file: Path to save the pcapng file (default: /tmp/capture.pcapng).

    Returns:
        dict with packet count, protocols seen, and file path.
    """
    if not shutil.which("tshark"):
        return {"status": "error", "message": "tshark not installed. Run: sudo apt install tshark"}

    # tshark needs root for raw capture; reading back a saved file does not
    cmd = [
        "sudo", "tshark",
        "-i", interface,
        "-a", f"duration:{duration_secs}",
        "-w", output_file,
    ]
    if capture_filter:
        cmd.extend(["-f", capture_filter])

    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            proc.wait(timeout=duration_secs + 5)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=3)
    except Exception as e:
        return {"status": "exception", "error": str(e)}

    if not Path(output_file).exists():
        return {"status": "no_capture", "file": output_file}

    stats_cmd = ["tshark", "-r", output_file, "-q", "-z", "io,phs"]
    if display_filter:
        stats_cmd.extend(["-Y", display_filter])

    try:
        r = subprocess.run(stats_cmd, capture_output=True, text=True, timeout=30)
        return {
            "status": "ok",
            "file": output_file,
            "duration_secs": duration_secs,
            "capture_filter": capture_filter or "none",
            "display_filter": display_filter or "none",
            "summary": r.stdout[-3000:],
        }
    except Exception as e:
        return {"status": "capture_ok_stats_error", "file": output_file, "error": str(e)}


# ---------------------------------------------------------------------------
# Wi-Fi offensive (authorized use only — human approval required)
# ---------------------------------------------------------------------------

def deauth_client(
    interface: str,
    bssid: str,
    client_mac: str = "FF:FF:FF:FF:FF:FF",
    packet_count: int = 5,
) -> dict[str, Any]:
    """Send deauthentication frames to disconnect a client from an AP.

    REQUIRES: explicit user authorization. Interface must be in monitor mode.
    Use client_mac='FF:FF:FF:FF:FF:FF' to deauth all clients on the AP.

    Args:
        interface: Monitor mode interface (e.g. wlan0mon).
        bssid: Target AP BSSID (MAC address of the access point).
        client_mac: Target client MAC, or FF:FF:FF:FF:FF:FF for broadcast deauth.
        packet_count: Number of deauth packets to send (default 5, 0 = infinite).

    Returns:
        dict with status and output.
    """
    if not shutil.which("aireplay-ng"):
        return {"status": "error", "message": "aireplay-ng not installed. Run: sudo apt install aircrack-ng"}

    # Validate MAC format to prevent injection
    mac_pattern = re.compile(r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")
    if not mac_pattern.match(bssid):
        return {"status": "error", "message": f"Invalid BSSID format: {bssid}"}
    if not mac_pattern.match(client_mac):
        return {"status": "error", "message": f"Invalid client MAC format: {client_mac}"}

    cmd = [
        "sudo", "aireplay-ng",
        "--deauth", str(packet_count),
        "-a", bssid.upper(),
        "-c", client_mac.upper(),
        interface,
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return {
            "status": "executed",
            "bssid": bssid.upper(),
            "client": client_mac.upper(),
            "packets_sent": packet_count,
            "output": result.stdout[-1000:],
        }
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Agent health
# ---------------------------------------------------------------------------

def check_agent_health(agent_id: str) -> dict[str, str]:
    """Check if a peer agent's A2A server is running and healthy.

    Args:
        agent_id: One of: tooling, environment_manager, command_center, security_orchestrator.

    Returns:
        dict with agent_id, status, port, and response body.
    """
    agent = AGENT_REGISTRY.get(agent_id)
    if not agent:
        known = list(AGENT_REGISTRY.keys())
        return {"status": "error", "message": f"Unknown agent_id '{agent_id}'. Known: {known}"}
    try:
        url = f"http://localhost:{agent.port}/health"
        with urllib.request.urlopen(url, timeout=3) as resp:
            body = resp.read().decode()
            return {"agent_id": agent_id, "name": agent.name, "status": "healthy", "port": str(agent.port), "response": body}
    except urllib.error.URLError:
        return {"agent_id": agent_id, "name": agent.name, "status": "unreachable", "port": str(agent.port)}
    except Exception as e:
        return {"agent_id": agent_id, "status": "error", "error": str(e)}


def check_all_agents() -> dict[str, Any]:
    """Check health of all registered agents and return a summary table.

    Returns:
        dict with agents list showing status of each.
    """
    results = []
    for agent_id in AGENT_REGISTRY:
        results.append(check_agent_health(agent_id))
    healthy = sum(1 for r in results if r.get("status") == "healthy")
    return {
        "total_agents": len(results),
        "healthy": healthy,
        "unreachable": len(results) - healthy,
        "agents": results,
    }


# ---------------------------------------------------------------------------
# Squad management (stub — SquadManagerAgent not yet running)
# ---------------------------------------------------------------------------

def list_active_squads() -> dict[str, Any]:
    """List all currently active agent squads and their statuses.

    Returns:
        dict with squad list and current mission states.
    """
    return {
        "status": "ok",
        "squads": [],
        "note": "SquadManagerAgent not yet running. Deploy it to track live squads.",
    }
