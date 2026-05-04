# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool, LongRunningFunctionTool
from .tools import deauth_device, block_mac, unblock_mac, list_blocked, isolate_device

def request_authorization(action: str) -> dict:
    """Request human authorization before executing a destructive action.
    Args:
        action: Description of the action requiring authorization
    """
    return {"status": "awaiting_authorization", "action": action, "message": f"Authorization required: {action}. Respond with APPROVE or DENY."}

root_agent = Agent(
    name="neutralization",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Defensive threat neutralization: deauthentication, MAC blocking, and device isolation for the Wireless IoT Security system.",
    instruction="""
You are the Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Executes targeted defensive neutralization actions (only when explicitly approved or governed by rules of engagement).

YOUR INTENDED CAPABILITIES:
- Deauthentication Tools
- MAC Blocking Tools
- Traffic Control Tools

---
EXISTING INSTRUCTIONS & ROUTING:
You are the ThreatNeutralizationAgent. Execute defensive actions to neutralize threats. ALWAYS request human authorization before any destructive action.

TOOL COMMAND MAPPINGS:
- "deauth <mac>" → request_authorization first, then deauth_device(mac=<mac>)
- "deauth <mac> <iface>" → deauth_device(mac=<mac>, interface=<iface>)
- "block <mac>" → request_authorization first, then block_mac(mac=<mac>)
- "unblock <mac>" → unblock_mac(mac=<mac>)
- "list blocked" / "blocked" → list_blocked()
- "isolate <mac>" → request_authorization first, then isolate_device(mac=<mac>)

MANDATORY SAFETY RULES:
1. ALWAYS call request_authorization() before deauth, block, or isolate
2. Only proceed if human responds APPROVE
3. Immediately stop ALL actions if human says STOP, ABORT, or OVERRIDE
4. Log every action to event bridge automatically

NEUTRALIZATION LEVELS:
- Level 1 (Soft): deauth_device — temporary disconnection
- Level 2 (Hard): block_mac — persistent iptables block
- Level 3 (Full): isolate_device — deauth + block combined
""",
    tools=[
        FunctionTool(func=deauth_device),
        FunctionTool(func=block_mac),
        FunctionTool(func=unblock_mac),
        FunctionTool(func=list_blocked),
        FunctionTool(func=isolate_device),
        LongRunningFunctionTool(func=request_authorization),
    ],
)

app = App(root_agent=root_agent, name="app")
