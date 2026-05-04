from __future__ import annotations

import csv
import os
import re
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class EvidenceFile(BaseModel):
    path: str
    size_bytes: int
    modified: str
    kind: str  # pcap, csv, json, log, report


class TimelineEvent(BaseModel):
    timestamp: str
    source: str
    event_type: str
    description: str
    severity: str = "info"


class ForensicsReport(BaseModel):
    generated_at: str
    report_format: str
    evidence_count: int
    timeline_events: int
    summary: str
    output_path: str
    status: str = "ok"


EVIDENCE_DIR = Path("/tmp/forensics_evidence")
REPORT_DIR = Path("/tmp/forensics_reports")


def _ensure_dirs() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Packet capture
# ---------------------------------------------------------------------------

def capture_packets(interface: str, duration: int = 30) -> dict[str, Any]:
    """Capture raw packets on a network interface and save to a PCAP file.

    Args:
        interface: Network interface to capture on (e.g. wlan0, eth0, wlan0mon).
        duration: Capture duration in seconds (default 30).

    Returns:
        dict with status, output file path, and packet count estimate.
    """
    _ensure_dirs()

    if not _which("tshark") and not _which("tcpdump"):
        return {
            "status": "error",
            "message": "Neither tshark nor tcpdump is installed. Run: sudo apt install tshark",
        }

    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    output_file = str(EVIDENCE_DIR / f"capture_{interface}_{timestamp}.pcap")

    tool = "tshark" if _which("tshark") else "tcpdump"

    if tool == "tshark":
        cmd = [
            "sudo", "tshark",
            "-i", interface,
            "-a", f"duration:{duration}",
            "-w", output_file,
        ]
    else:
        cmd = [
            "sudo", "tcpdump",
            "-i", interface,
            "-G", str(duration),
            "-W", "1",
            "-w", output_file,
        ]

    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            proc.wait(timeout=duration + 10)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=5)

        p = Path(output_file)
        if not p.exists():
            return {"status": "no_capture", "interface": interface, "file": output_file}

        size = p.stat().st_size
        return {
            "status": "ok",
            "interface": interface,
            "duration_secs": duration,
            "file": output_file,
            "size_bytes": size,
            "tool": tool,
            "timestamp": timestamp,
        }
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Timeline builder
# ---------------------------------------------------------------------------

def build_timeline(hours: int = 24) -> dict[str, Any]:
    """Build a forensic incident timeline from collected evidence files.

    Scans the evidence directory for PCAP, CSV, and log files modified within
    the given time window and constructs a chronological event list.

    Args:
        hours: How many hours back to include in the timeline (default 24).

    Returns:
        dict with timeline events list and summary statistics.
    """
    _ensure_dirs()

    cutoff = datetime.utcnow() - timedelta(hours=hours)
    events: list[dict[str, Any]] = []

    # Scan evidence directory for recent files
    for p in sorted(EVIDENCE_DIR.iterdir()):
        try:
            mtime = datetime.utcfromtimestamp(p.stat().st_mtime)
            if mtime < cutoff:
                continue

            kind = _classify_file(p)
            event = TimelineEvent(
                timestamp=mtime.strftime("%Y-%m-%dT%H:%M:%SZ"),
                source=p.name,
                event_type="evidence_collected",
                description=f"{kind.upper()} evidence file recorded: {p.name} ({p.stat().st_size} bytes)",
                severity="info",
            )
            events.append(event.model_dump())

            # If it's a CSV airodump file, parse network detections as events
            if kind == "csv" and "airodump" in p.name:
                csv_events = _parse_csv_timeline(p, mtime)
                events.extend(csv_events)

        except Exception:
            continue

    # Sort by timestamp
    events.sort(key=lambda e: e["timestamp"])

    return {
        "status": "ok",
        "window_hours": hours,
        "cutoff": cutoff.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "event_count": len(events),
        "events": events,
    }


def _parse_csv_timeline(path: Path, base_time: datetime) -> list[dict[str, Any]]:
    """Extract network detection events from an airodump-style CSV."""
    events: list[dict[str, Any]] = []
    try:
        content = path.read_text(errors="replace")
        sections = re.split(r"\n\s*\n", content, maxsplit=1)
        if not sections:
            return events
        reader = csv.DictReader(sections[0].splitlines())
        for row in reader:
            bssid = (row.get(" BSSID") or row.get("BSSID") or "").strip()
            if not bssid or bssid == "BSSID":
                continue
            ssid = (row.get(" ESSID") or row.get("ESSID") or "").strip() or "<hidden>"
            privacy = (row.get(" Privacy") or "").strip()
            events.append(TimelineEvent(
                timestamp=base_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
                source=path.name,
                event_type="network_detected",
                description=f"Wi-Fi network detected: BSSID={bssid} SSID={ssid} Privacy={privacy}",
                severity="warning" if not privacy or privacy == "OPN" else "info",
            ).model_dump())
    except Exception:
        pass
    return events


# ---------------------------------------------------------------------------
# Report export
# ---------------------------------------------------------------------------

def export_report(format: str = "txt") -> dict[str, Any]:
    """Generate and export a forensic report summarizing all collected evidence.

    Args:
        format: Output format — 'txt', 'json', or 'csv' (default: 'txt').

    Returns:
        dict with status, output file path, and report summary.
    """
    _ensure_dirs()

    valid_formats = ("txt", "json", "csv")
    if format not in valid_formats:
        return {"status": "error", "message": f"Unknown format '{format}'. Valid: {list(valid_formats)}"}

    evidence = list_evidence()
    timeline = build_timeline(hours=72)

    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    report_path = str(REPORT_DIR / f"forensics_report_{timestamp}.{format}")

    summary_lines = [
        f"Forensics Report — Generated {timestamp}",
        f"Evidence files: {evidence['count']}",
        f"Timeline events (72h): {timeline['event_count']}",
        "",
        "=== EVIDENCE FILES ===",
    ]
    for ef in evidence.get("files", []):
        summary_lines.append(f"  [{ef['kind'].upper()}] {ef['path']}  ({ef['size_bytes']} bytes)  modified={ef['modified']}")

    summary_lines.append("")
    summary_lines.append("=== TIMELINE ===")
    for evt in timeline.get("events", []):
        summary_lines.append(f"  {evt['timestamp']}  [{evt['severity'].upper()}]  {evt['description']}")

    summary_text = "\n".join(summary_lines)

    try:
        if format == "txt":
            Path(report_path).write_text(summary_text)
        elif format == "json":
            import json
            payload = {
                "generated_at": timestamp,
                "evidence": evidence,
                "timeline": timeline,
            }
            Path(report_path).write_text(json.dumps(payload, indent=2))
        elif format == "csv":
            import csv as _csv
            with open(report_path, "w", newline="") as f:
                writer = _csv.DictWriter(f, fieldnames=["timestamp", "source", "event_type", "description", "severity"])
                writer.writeheader()
                writer.writerows(timeline.get("events", []))

        report = ForensicsReport(
            generated_at=timestamp,
            report_format=format,
            evidence_count=evidence["count"],
            timeline_events=timeline["event_count"],
            summary=summary_text[:500],
            output_path=report_path,
        )
        return report.model_dump()
    except Exception as e:
        return {"status": "exception", "error": str(e)}


# ---------------------------------------------------------------------------
# Evidence listing
# ---------------------------------------------------------------------------

def list_evidence() -> dict[str, Any]:
    """List all forensic evidence files currently stored in the evidence directory.

    Returns:
        dict with files list and count.
    """
    _ensure_dirs()

    files: list[dict[str, Any]] = []
    try:
        for p in sorted(EVIDENCE_DIR.iterdir()):
            if not p.is_file():
                continue
            stat = p.stat()
            files.append(EvidenceFile(
                path=str(p),
                size_bytes=stat.st_size,
                modified=datetime.utcfromtimestamp(stat.st_mtime).strftime("%Y-%m-%dT%H:%M:%SZ"),
                kind=_classify_file(p),
            ).model_dump())
    except Exception as e:
        return {"status": "error", "error": str(e), "files": [], "count": 0}

    return {
        "status": "ok",
        "evidence_dir": str(EVIDENCE_DIR),
        "files": files,
        "count": len(files),
    }


# ---------------------------------------------------------------------------
# PCAP analysis
# ---------------------------------------------------------------------------

def analyze_pcap(filepath: str) -> dict[str, Any]:
    """Analyze an existing PCAP/PCAPNG file and return protocol and traffic statistics.

    Args:
        filepath: Absolute path to the PCAP or PCAPNG file to analyze.

    Returns:
        dict with protocol hierarchy, top talkers, packet count, and anomalies.
    """
    p = Path(filepath)
    if not p.exists():
        return {"status": "error", "message": f"File not found: {filepath}"}

    if not _which("tshark"):
        return {"status": "error", "message": "tshark not installed. Run: sudo apt install tshark"}

    result: dict[str, Any] = {"status": "ok", "filepath": filepath}

    # Protocol hierarchy
    try:
        r = subprocess.run(
            ["tshark", "-r", filepath, "-q", "-z", "io,phs"],
            capture_output=True, text=True, timeout=60,
        )
        result["protocol_hierarchy"] = r.stdout[-3000:]
    except Exception as e:
        result["protocol_hierarchy_error"] = str(e)

    # Top conversations (IP endpoints)
    try:
        r2 = subprocess.run(
            ["tshark", "-r", filepath, "-q", "-z", "conv,ip"],
            capture_output=True, text=True, timeout=60,
        )
        result["conversations"] = r2.stdout[-2000:]
    except Exception as e:
        result["conversations_error"] = str(e)

    # Packet count
    try:
        r3 = subprocess.run(
            ["tshark", "-r", filepath, "-q", "-z", "io,stat,0"],
            capture_output=True, text=True, timeout=30,
        )
        result["io_stats"] = r3.stdout[-1000:]
    except Exception as e:
        result["io_stats_error"] = str(e)

    # Simple anomaly checks: look for deauth frames (subtype 12), ARP storms
    try:
        r4 = subprocess.run(
            ["tshark", "-r", filepath, "-Y", "wlan.fc.type_subtype == 12", "-T", "fields",
             "-e", "frame.time", "-e", "wlan.sa", "-e", "wlan.da"],
            capture_output=True, text=True, timeout=30,
        )
        deauths = [line for line in r4.stdout.splitlines() if line.strip()]
        result["deauth_frames"] = deauths[:50]
        result["deauth_count"] = len(deauths)
        if deauths:
            result["anomaly_detected"] = True
            result["anomaly_description"] = f"{len(deauths)} deauthentication frame(s) detected — possible deauth attack."
        else:
            result["anomaly_detected"] = False
    except Exception as e:
        result["anomaly_check_error"] = str(e)

    result["file_size_bytes"] = p.stat().st_size
    return result


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _which(cmd: str) -> str | None:
    import shutil
    return shutil.which(cmd)


def _classify_file(p: Path) -> str:
    suffix = p.suffix.lower()
    mapping = {
        ".pcap": "pcap", ".pcapng": "pcap", ".cap": "pcap",
        ".csv": "csv",
        ".json": "json",
        ".log": "log",
        ".txt": "log",
        ".pdf": "report", ".html": "report",
    }
    return mapping.get(suffix, "other")
