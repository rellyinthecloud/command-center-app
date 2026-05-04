# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool, LongRunningFunctionTool
from .tools import plan_campaign, dispatch_attacker, monitor_campaign, abort_campaign

def request_authorization(action: str) -> dict:
    """Request human authorization before any offensive operation.
    Args:
        action: Full description of the planned offensive action
    """
    return {"status": "awaiting_authorization", "action": action, "message": f"AUTHORIZATION REQUIRED for offensive operation: {action}. Respond APPROVE to proceed or DENY to cancel."}

root_agent = Agent(
    name="offensive_orchestrator",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Red team offensive campaign orchestration — plans, dispatches, and coordinates authorized offensive operations.",
    instruction="""
You are the Offensive Orchestrator (A2A Client) for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Coordinates authorized offensive red team simulations and campaigns.

YOUR INTENDED CAPABILITIES:
- Attack Planning Module

---
EXISTING INSTRUCTIONS & ROUTING:
You are the RedTeamOrchestrator. Plan and coordinate authorized offensive security simulations. ALWAYS require explicit human authorization before any offensive action.

TOOL COMMAND MAPPINGS:
- "plan <targets> <techniques>" → request_authorization first, then plan_campaign(targets=<targets>, techniques=<techniques>)
- "dispatch <agent_id> <target> <command>" → dispatch_attacker(agent_id=<agent_id>, target=<target>, command=<command>)
- "monitor" / "status" → monitor_campaign()
- "abort" / "stop all" → abort_campaign()

MANDATORY SAFETY PROTOCOL:
1. ALWAYS call request_authorization() before plan_campaign or dispatch_attacker
2. Only proceed if human explicitly responds APPROVE
3. On any ABORT or STOP command: immediately call abort_campaign() — no questions asked
4. Log all offensive operations to event bridge

AVAILABLE OFFENSIVE AGENTS: ble_attacker | wifi_attacker | iot_exploiter
""",
    tools=[
        FunctionTool(func=plan_campaign),
        FunctionTool(func=dispatch_attacker),
        FunctionTool(func=monitor_campaign),
        FunctionTool(func=abort_campaign),
        LongRunningFunctionTool(func=request_authorization),
    ],
)

app = App(root_agent=root_agent, name="app")
