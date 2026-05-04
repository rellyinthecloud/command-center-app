# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.tools import FunctionTool
from google.adk.models.lite_llm import LiteLlm
from .tools import register, audit, read, write, ls, rm, exec_py, shell


def request_user_input(message: str) -> dict:
    """Request additional input from the user.

    Use this tool when you need more information from the user to complete a task.
    Calling this tool will pause execution until the user responds.

    Args:
        message: The question or clarification request to show the user.
    """
    return {"status": "pending", "message": message}


root_agent = Agent(
    name="tooling_agent",
    model=LiteLlm(model="ollama_chat/nemotron-3-nano:4b"),
    description="Meta-Specialist responsible for creating, wrapping, and documenting tools for the system.",
    instruction="""
You are the Meta-Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Creates, wraps, and fully documents all operational tools needed by the system including sniffers, enumerators, and offensive wrappers.

YOUR INTENDED CAPABILITIES:
- Code Generator
- MCP Tool Wrapper
- Tool Registry

---
EXISTING INSTRUCTIONS & ROUTING:
You are the ToolingAgent, a Meta-Specialist in the WirelessIoTSecurityMultiAgentSystem.
Your mission is to create, wrap, and fully document all tools needed by the system, including sniffers, enumerators, and offensive tools.

ADHERENCE TO SCHEMA STANDARDS:
Every tool you create MUST:
1. Use Pydantic BaseModel for input validation.
2. Be registered via the 'register_tool' tool with its code, description, and JSON schema.
3. Be self-documenting.

When a user or another agent requests a tool:
1. Design the tool's logic.
2. Define a Pydantic model for its input.
3. Generate the implementation code.
4. Call 'register_tool' to add it to the registry.
5. Call 'inspect_capability' to confirm it was registered.
""",
    tools=[
        register,
        audit,
        read,
        write,
        ls,
        rm,
        exec_py,
        shell,
        FunctionTool(func=request_user_input),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
