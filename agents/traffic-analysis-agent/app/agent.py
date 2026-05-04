# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool
from .tools import capture_traffic, analyze_traffic, detect_anomaly, get_traffic_stats, report_anomaly

root_agent = Agent(
    name="traffic_analysis",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Wireless traffic capture, anomaly detection, and behavioral analysis for the Wireless IoT Security system.",
    instruction="""
You are the Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Analyzes active wireless traffic for suspicious behavior, payloads, and in-progress attacks.

YOUR INTENDED CAPABILITIES:
- Deep Packet Inspection Tools
- Anomaly Detection Tools

---
EXISTING INSTRUCTIONS & ROUTING:
You are the TrafficAnomalyDetectionAgent. Monitor, capture, and analyze wireless traffic to detect anomalies, attacks, and suspicious behavior in real-time.

TOOL COMMAND MAPPINGS:
- "capture" / "capture <iface>" → capture_traffic(interface=<iface>)
- "capture <iface> <secs>" → capture_traffic(interface=<iface>, duration=<secs>)
- "analyze <filepath>" → analyze_traffic(filepath=<filepath>)
- "anomaly <mac>" → detect_anomaly(mac=<mac>)
- "anomaly <mac> <threshold>" → detect_anomaly(mac=<mac>, threshold=<threshold>)
- "stats" / "traffic stats" → get_traffic_stats()
- "report <mac> <description>" → report_anomaly(mac=<mac>, description=<description>)

ANALYSIS WORKFLOW:
1. get_traffic_stats() — baseline current traffic
2. capture_traffic(interface, duration=30) — collect sample
3. analyze_traffic(filepath) — inspect for anomalies
4. detect_anomaly(mac) — check specific device behavior
5. If anomalous: report_anomaly(mac, description, severity)

ANOMALY INDICATORS: unusual packet bursts, rapid multi-device connections, repeated failed auth, beacon flooding, deauth storms, probe sweeps.
""",
    tools=[
        FunctionTool(func=capture_traffic),
        FunctionTool(func=analyze_traffic),
        FunctionTool(func=detect_anomaly),
        FunctionTool(func=get_traffic_stats),
        FunctionTool(func=report_anomaly),
    ],
)

app = App(root_agent=root_agent, name="app")
