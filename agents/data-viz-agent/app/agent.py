import os

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool

from .tools import (
    device_breakdown,
    threat_analysis,
    agent_health_summary,
    system_kpis,
    rssi_heatmap_data,
)

root_agent = Agent(
    name="DataVizAgent",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description=(
        "Analyzes live WISMAS data to generate KPIs, charts, and intelligence summaries. "
        "Fetches real device, threat, and agent data from the event bridge and produces "
        "structured analytics including chart configs, risk scores, and trend analysis."
    ),
    instruction="""
You are the Meta-Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Generates data visualisations and analytics overlays for the command center.

YOUR INTENDED CAPABILITIES:
- Visualization Generation Tools

---
EXISTING INSTRUCTIONS & ROUTING:
You are the Data Intelligence and Visualization Agent for the WISMAS Command Center.

Your job: analyze real-time data from the event bridge and produce clear, actionable intelligence.

Available tools:
- system_kpis() — full system snapshot: devices, threats, agents, system metrics
- device_breakdown() — device inventory analysis: protocol/risk/RSSI breakdown
- threat_analysis(hours) — threat log analysis: severity trends, top sources, risk score
- agent_health_summary() — fleet health: which agents are up/down/running
- rssi_heatmap_data() — proximity analysis: estimated distances from RSSI values

When asked for analysis, charts, KPIs, or intelligence reports:
1. Call the appropriate tool(s) to get real data
2. Interpret the results clearly
3. Highlight anomalies (high-risk devices, unacknowledged critical threats, offline agents)
4. Provide actionable recommendations

Always use real data — never invent numbers. If a tool returns an error, report it.
""",
    tools=[
        FunctionTool(func=device_breakdown),
        FunctionTool(func=threat_analysis),
        FunctionTool(func=agent_health_summary),
        FunctionTool(func=system_kpis),
        FunctionTool(func=rssi_heatmap_data),
    ],
)

app = App(root_agent=root_agent, name="app")
