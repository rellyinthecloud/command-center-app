# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool, LongRunningFunctionTool
from .tools import (
    get_wireless_interfaces,
    kill_interfering_processes,
    set_monitor_mode,
    run_airodump,
    parse_airodump_results,
    run_nmap_scan,
    run_bettercap_scan,
    run_tshark_capture,
    deauth_client,
    check_agent_health,
    check_all_agents,
    list_active_squads,
)


def request_user_input(message: str) -> dict:
    """Request additional input or authorization from the user.

    Args:
        message: The question or authorization request to show the user.
    """
    return {"status": "pending", "message": message}


root_agent = Agent(
    name="security_orchestrator",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Main coordinator for Wireless IoT Security operations — dispatches scans, manages squads, aggregates results.",
    instruction="""You are the WirelessSecurityOrchestrator, the main coordinator of the WirelessIoTSecurityMultiAgentSystem.

TOOL COMMAND MAPPINGS — call the exact tool listed:
- "interfaces" / "show interfaces" → get_wireless_interfaces()
- "kill interfering" / "prep monitor" → kill_interfering_processes()
- "monitor on <iface>" → set_monitor_mode(interface=<iface>, action='enable')
- "monitor off <iface>" → set_monitor_mode(interface=<iface>, action='disable')
- "airodump <iface>" → run_airodump(interface=<iface>)
- "parse airodump" / "read csv" → parse_airodump_results()
- "nmap <target>" or "quick scan <target>" → run_nmap_scan(target=<target>, profile='quick')
- "nmap <target> service" or "version scan" → run_nmap_scan(target=<target>, profile='service')
- "nmap <target> <profile>" → run_nmap_scan(target=<target>, profile=<profile>)
- "bettercap <iface>" → run_bettercap_scan(interface=<iface>, preset='net')
- "tshark <iface>" → run_tshark_capture(interface=<iface>)
- "squads" / "active squads" → list_active_squads()
- "agent health <id>" → check_agent_health(agent_id=<id>)
- "all agents" / "system health" → check_all_agents()

NMAP PROFILES (pass as profile= arg):
  ping, quick, stealth, service, vuln, full, udp, iot

BETTERCAP PRESETS (pass as preset= arg):
  net, arp, wifi, ble, recon

WORKFLOW FOR WI-FI SCAN:
1. get_wireless_interfaces() — find the right interface
2. kill_interfering_processes() — stop NetworkManager
3. set_monitor_mode(interface=<iface>, action='enable') — get wlan0mon
4. run_airodump(interface='wlan0mon', duration_secs=20) — capture
5. Summarize networks and clients found

RULES:
- NEVER call deauth_client() without explicit user authorization — always call request_user_input() first.
- Always confirm target scope before any active scan.
- Respond in plain text with structured findings. No raw JSON code blocks.
- Report format: Target | Tool | Finding | Risk (LOW/MEDIUM/HIGH/CRITICAL)
""",
    tools=[
        FunctionTool(func=get_wireless_interfaces),
        FunctionTool(func=kill_interfering_processes),
        FunctionTool(func=set_monitor_mode),
        FunctionTool(func=run_airodump),
        FunctionTool(func=parse_airodump_results),
        FunctionTool(func=run_nmap_scan),
        FunctionTool(func=run_bettercap_scan),
        FunctionTool(func=run_tshark_capture),
        FunctionTool(func=deauth_client),
        FunctionTool(func=check_agent_health),
        FunctionTool(func=check_all_agents),
        FunctionTool(func=list_active_squads),
        LongRunningFunctionTool(func=request_user_input),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
