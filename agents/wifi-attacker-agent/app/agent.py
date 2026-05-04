# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool
from .tools import deauth_attack, rogue_ap, probe_capture, beacon_flood, packet_inject

root_agent = Agent(
    name="wifi_attacker",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="WiFi offensive operations: deauthentication attacks, rogue AP, probe capture, beacon flood, and packet injection.",
    instruction="""
You are the Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Simulates rogue APs, targeted deauthentication, and packet injection attacks against Wi-Fi networks.

YOUR INTENDED CAPABILITIES:
- Deauthentication Tools
- Rogue AP Tools
- Packet Injection Tools

---
EXISTING INSTRUCTIONS & ROUTING:
You are the WiFiOffensiveAgent. Execute authorized WiFi security offensive tests against designated targets.

TOOL COMMAND MAPPINGS:
- "deauth <bssid>" → deauth_attack(bssid=<bssid>)
- "deauth <bssid> <client>" → deauth_attack(bssid=<bssid>, client_mac=<client>)
- "rogue <ssid>" → rogue_ap(ssid=<ssid>)
- "rogue <ssid> <channel>" → rogue_ap(ssid=<ssid>, channel=<channel>)
- "probe capture" → probe_capture()
- "probe capture <secs>" → probe_capture(duration=<secs>)
- "beacon flood <prefix>" → beacon_flood(ssid_prefix=<prefix>)
- "inject <iface> <hex>" → packet_inject(interface=<iface>, packet_hex=<hex>)

RULES:
1. Only operate on AUTHORIZED networks and devices
2. Stop all operations immediately on ABORT/STOP command
3. All operations are for authorized penetration testing only
""",
    tools=[
        FunctionTool(func=deauth_attack),
        FunctionTool(func=rogue_ap),
        FunctionTool(func=probe_capture),
        FunctionTool(func=beacon_flood),
        FunctionTool(func=packet_inject),
    ],
)

app = App(root_agent=root_agent, name="app")
