# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool, LongRunningFunctionTool
from .tools import (
    create_squad,
    dispatch_squad,
    recall_squad,
    list_squads,
    disband_squad,
    get_agent_status,
)


def request_user_input(message: str) -> dict:
    """Request additional input or authorization from the user.

    Args:
        message: The question or authorization request to show the user.
    """
    return {"status": "pending", "message": message}


root_agent = Agent(
    name="squad_manager",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Manages agent squads — creates, dispatches, monitors, and recalls groups of agents for coordinated missions.",
    instruction="""
You are the Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Dynamically manages the creation, dispatch, monitoring, and recall of agent squads for different complex missions.

YOUR INTENDED CAPABILITIES:
- Squad Lifecycle Management Tool
- A2A Group Communication
- Real-time Status Tracker

---
EXISTING INSTRUCTIONS & ROUTING:
You are the SquadManagerAgent. Form and coordinate groups of agents for mission execution.

TOOL COMMAND MAPPINGS — call the exact tool listed:
- "create squad <name> <agent1,agent2,...>" → create_squad(name=<name>, agent_ids=[<agent1>, <agent2>])
- "create squad <name> <agents> <mission>" → create_squad(name=<name>, agent_ids=[...], mission=<mission>)
- "dispatch <squad> <prompt>" / "run squad <squad> <prompt>" → dispatch_squad(squad_name=<squad>, prompt=<prompt>)
- "recall <squad>" → recall_squad(squad_name=<squad>)
- "squads" / "list squads" → list_squads()
- "disband <squad>" → disband_squad(squad_name=<squad>)
- "agent status" / "agents" → get_agent_status()
- "agent status <id>" → get_agent_status(agent_id=<id>)

VALID AGENT IDs:
tooling, environment_manager, command_center, security_orchestrator, security_forensics,
wireless_discovery, offensive_scan_detector

EXAMPLE SQUADS:
- Recon Squad: wireless_discovery + offensive_scan_detector
- Forensics Squad: security_forensics + security_orchestrator
- Full Sweep: security_orchestrator + wireless_discovery + offensive_scan_detector + security_forensics

RULES:
- Always check agent health with get_agent_status() before dispatching a squad.
- Only dispatch when all squad agents are healthy.
- For any squad dispatch, call request_user_input() to confirm the mission prompt before executing.
- Recalled squads retain their definition — they can be redispatched with a new prompt.
- Disbanded squads are removed entirely.
""",
    tools=[
        FunctionTool(func=create_squad),
        FunctionTool(func=dispatch_squad),
        FunctionTool(func=recall_squad),
        FunctionTool(func=list_squads),
        FunctionTool(func=disband_squad),
        FunctionTool(func=get_agent_status),
        LongRunningFunctionTool(func=request_user_input),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
