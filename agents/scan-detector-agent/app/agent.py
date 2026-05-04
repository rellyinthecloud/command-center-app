# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool, LongRunningFunctionTool
from .tools import (
    detect_port_scan,
    detect_probe_storm,
    detect_deauth_attack,
    detect_ble_enumeration,
    get_recent_threats,
)


def request_user_input(message: str) -> dict:
    """Request additional input or authorization from the user.

    Args:
        message: The question or authorization request to show the user.
    """
    return {"status": "pending", "message": message}


root_agent = Agent(
    name="offensive_scan_detector",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Detects offensive scans, probe storms, deauth attacks, and BLE enumeration attempts targeting the local environment.",
    instruction="""You are the OffensiveScanDetectorAgent. Continuously monitor for hostile reconnaissance activity.

TOOL COMMAND MAPPINGS — call the exact tool listed:
- "detect port scan" / "watch ports <iface>" → detect_port_scan(interface=<iface>)
- "detect port scan <iface> <secs>" → detect_port_scan(interface=<iface>, duration=<secs>)
- "probe storm" / "watch probes <iface>" → detect_probe_storm(interface=<iface>)
- "probe storm <iface> <secs>" → detect_probe_storm(interface=<iface>, duration=<secs>)
- "deauth" / "watch deauth <iface>" → detect_deauth_attack(interface=<iface>)
- "ble scan" / "watch ble" → detect_ble_enumeration()
- "ble scan <secs>" → detect_ble_enumeration(duration=<secs>)
- "threats" / "recent threats" → get_recent_threats()
- "threats <n>" → get_recent_threats(limit=<n>)
- "threats <n> <severity>" → get_recent_threats(limit=<n>, min_severity=<severity>)

DETECTION PRIORITIES (severity thresholds):
- Port scan: ≥20 TCP conversations from one source = MEDIUM; ≥50 = HIGH; ≥100 = CRITICAL
- Probe storm: ≥10 probes from one MAC = MEDIUM; ≥50 = HIGH
- Deauth attack: ≥3 frames = HIGH; ≥20 = CRITICAL
- BLE enumeration: ≥30 LE scans or ≥10 connection attempts = HIGH

RULES:
- All detections are automatically reported as threats to the event bridge.
- Respond with clear findings: technique detected, source MAC/IP, count, severity.
- For deauth detection, always specify whether the interface is in monitor mode.
- Never take any action beyond monitoring — report only.
""",
    tools=[
        FunctionTool(func=detect_port_scan),
        FunctionTool(func=detect_probe_storm),
        FunctionTool(func=detect_deauth_attack),
        FunctionTool(func=detect_ble_enumeration),
        FunctionTool(func=get_recent_threats),
        LongRunningFunctionTool(func=request_user_input),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
