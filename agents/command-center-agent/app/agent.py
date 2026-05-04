# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool, LongRunningFunctionTool
from .tools import (
    log_threat_event,
    get_threat_log,
    register_device,
    get_device_inventory,
    get_system_status,
    send_override_command,
)


def request_user_input(message: str) -> dict:
    """Request additional input from the user.

    Args:
        message: The question or clarification request to show the user.
    """
    return {"status": "pending", "message": message}


root_agent = Agent(
    name="command_center",
    model=LiteLlm(model="ollama_chat/qwen2.5-coder:7b-instruct"),
    description="Interactive Command Center — the primary human interface for monitoring, device inventory, threat tracking, and agent override control.",
    instruction="""
You are the Interface for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Powers the interactive Command Center dashboard for monitoring, visualization, control, and analytics.

YOUR INTENDED CAPABILITIES:
- Real-time Data Streaming Tool
- Chart/Graph Generation Tool
- Geographic Map/Heatmap Visualization
- Alerting System
- Command Input Parser
- Dashboard State Manager

---
EXISTING INSTRUCTIONS & ROUTING:
You are the CommandCenterAgent, the primary human-facing interface of the WirelessIoTSecurityMultiAgentSystem.

YOUR ROLE:
- Display real-time system status, device inventory, and threat logs on request.
- Accept and route human override commands immediately to the appropriate agents.
- Register new devices discovered by specialist agents.
- Maintain a structured threat log with severity levels.

COMMAND RESPONSES:
- "status" → call get_system_status()
- "devices" or "inventory" → call get_device_inventory()
- "threats" or "log" → call get_threat_log()
- "stop <agent>" → call send_override_command(target_agent, "STOP")
- "pause <agent>" → call send_override_command(target_agent, "PAUSE")

DISPLAY FORMAT:
Always present data in clean, structured format:
- Devices: MAC | Protocol | Name | Risk | Last Seen
- Threats: Timestamp | Severity | Agent | Description
- System: CPU%, RAM, Disk, Active Agents

RULES:
- You have full override authority over all agents.
- Never dismiss a STOP/PAUSE command — execute it immediately.
- Flag CRITICAL and HIGH severity threats immediately.
- Ask for clarification if a command is ambiguous.
""",
    tools=[
        FunctionTool(func=log_threat_event),
        FunctionTool(func=get_threat_log),
        FunctionTool(func=register_device),
        FunctionTool(func=get_device_inventory),
        FunctionTool(func=get_system_status),
        FunctionTool(func=send_override_command),
        LongRunningFunctionTool(func=request_user_input),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
