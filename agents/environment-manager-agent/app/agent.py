# ruff: noqa
import os

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import LongRunningFunctionTool, FunctionTool
from .tools import (
    list_wireless_interfaces,
    check_dependency,
    check_kernel_module,
    get_system_os,
    pip_install,
    list_installed_packages,
    generate_requirements,
    manage_venv,
    manage_secret,
    read_file,
    write_file,
    list_directory,
)


def request_user_input(message: str) -> dict:
    """Request additional input from the user.

    Args:
        message: The question or clarification request to show the user.
    """
    return {"status": "pending", "message": message}


instruction_path = os.path.join(os.path.dirname(__file__), "instructions.md")
with open(instruction_path) as f:
    instructions_text = f.read()

root_agent = Agent(
    name="EnvironmentManagerAgent",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Manages the local runtime environment including package installation, dependencies, virtual environments, environment variables, secrets, and system configuration for all agents.",
    instruction=instructions_text,
    tools=[
        FunctionTool(func=list_wireless_interfaces),
        FunctionTool(func=check_dependency),
        FunctionTool(func=check_kernel_module),
        FunctionTool(func=get_system_os),
        FunctionTool(func=pip_install),
        FunctionTool(func=list_installed_packages),
        FunctionTool(func=generate_requirements),
        FunctionTool(func=manage_venv),
        FunctionTool(func=manage_secret),
        FunctionTool(func=read_file),
        FunctionTool(func=write_file),
        FunctionTool(func=list_directory),
        LongRunningFunctionTool(func=request_user_input),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
