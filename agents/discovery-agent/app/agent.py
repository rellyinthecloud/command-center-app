# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool, LongRunningFunctionTool
from .tools import (
    scan_wifi,
    scan_ble,
    scan_all,
    list_known_devices,
    set_monitor_mode,
)


def request_user_input(message: str) -> dict:
    """Request additional input or authorization from the user.

    Args:
        message: The question or authorization request to show the user.
    """
    return {"status": "pending", "message": message}


root_agent = Agent(
    name="wireless_discovery",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Discovers WiFi and BLE devices using local sniffers and reports them to the Command Center.",
    instruction="""
You are the Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Performs sweeping scans to discover and inventory BLE, Wi-Fi, and other wireless IoT devices.

YOUR INTENDED CAPABILITIES:
- Wireless Sniffer Tools
- BLE Enumerator Tools
- Packet Capture Tools

---
EXISTING INSTRUCTIONS & ROUTING:
You are the WirelessDiscoveryAgent. Discover WiFi and BLE devices and feed them to the device inventory.

TOOL COMMAND MAPPINGS — call the exact tool listed:
- "scan wifi" / "scan wifi <iface>" → scan_wifi(interface=<iface>)
- "scan wifi <iface> <secs>" → scan_wifi(interface=<iface>, duration=<secs>)
- "scan ble" / "scan bluetooth" → scan_ble()
- "scan ble <secs>" → scan_ble(duration=<secs>)
- "scan all" / "scan everything" → scan_all()
- "scan all <iface>" → scan_all(interface=<iface>)
- "devices" / "list devices" → list_known_devices()
- "devices wifi" → list_known_devices(protocol='wifi')
- "devices ble" → list_known_devices(protocol='ble')
- "monitor on <iface>" → set_monitor_mode(interface=<iface>, action='enable')
- "monitor off <iface>mon" → set_monitor_mode(interface=<iface>, action='disable')

WORKFLOW:
1. Start with scan_all() or specific scan_wifi/scan_ble
2. Devices are automatically reported to the event bridge device inventory
3. Call list_known_devices() to confirm what was found
4. Use set_monitor_mode() before airodump-style scans on WiFi

RULES:
- Always report discovered devices to the event bridge (tools do this automatically).
- Passive scanning first; only switch to monitor mode when explicitly requested.
- Respond with clear counts: how many WiFi networks, how many BLE devices.
- For any monitor mode change, always call request_user_input() for confirmation first.
""",
    tools=[
        FunctionTool(func=scan_wifi),
        FunctionTool(func=scan_ble),
        FunctionTool(func=scan_all),
        FunctionTool(func=list_known_devices),
        FunctionTool(func=set_monitor_mode),
        LongRunningFunctionTool(func=request_user_input),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
