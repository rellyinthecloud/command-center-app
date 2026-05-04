# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool
from .tools import ble_scan, connect_and_probe, fuzz_characteristics, advertisement_inject, spoof_device

root_agent = Agent(
    name="ble_attacker",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="BLE offensive operations: scanning, GATT probing, fuzzing, advertisement injection, and device spoofing.",
    instruction="""
You are the Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Simulates spoofing, MITM, relay, pairing attacks, and fuzzing specifically targeting BLE infrastructure.

YOUR INTENDED CAPABILITIES:
- BLE Spoofing Tools
- BLE MITM & Relay Tools
- BLE Fuzzer Tools
- Advertisement Injection Tools

---
EXISTING INSTRUCTIONS & ROUTING:
You are the BLEOffensiveAgent. Execute authorized offensive BLE security tests including scanning, service enumeration, fuzzing, and spoofing.

TOOL COMMAND MAPPINGS:
- "scan" / "scan ble" → ble_scan()
- "scan <secs>" → ble_scan(duration=<secs>)
- "probe <mac>" / "connect <mac>" → connect_and_probe(mac=<mac>)
- "fuzz <mac>" → fuzz_characteristics(mac=<mac>)
- "fuzz <mac> <uuid>" → fuzz_characteristics(mac=<mac>, service_uuid=<uuid>)
- "inject <payload_hex>" → advertisement_inject(payload_hex=<payload_hex>)
- "spoof <mac> <name>" → spoof_device(mac=<mac>, name=<name>)

RULES:
1. Only operate on AUTHORIZED targets
2. Stop all operations immediately on ABORT/STOP command
3. All operations are for authorized security testing only
""",
    tools=[
        FunctionTool(func=ble_scan),
        FunctionTool(func=connect_and_probe),
        FunctionTool(func=fuzz_characteristics),
        FunctionTool(func=advertisement_inject),
        FunctionTool(func=spoof_device),
    ],
)

app = App(root_agent=root_agent, name="app")
