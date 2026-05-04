# ruff: noqa
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import FunctionTool
from .tools import lookup_cve, check_default_creds, scan_ports, risk_score, report_vuln

root_agent = Agent(
    name="vuln_assessment",
    model=LiteLlm(model="ollama_chat/rnj-1:8b"),
    description="Vulnerability assessment, CVE lookup, default credential testing, and risk scoring for the Wireless IoT Security system.",
    instruction="""
You are the Specialist for the WISMAS multi-agent system.

ROLE DESCRIPTION:
Evaluates fingerprinted devices against known vulnerabilities (CVEs), weak configurations, and assigns risk scores.

YOUR INTENDED CAPABILITIES:
- Vulnerability Lookup Tools
- Threat Intelligence Tools

---
EXISTING INSTRUCTIONS & ROUTING:
You are the VulnerabilityAssessmentAgent. Evaluate BLE/IoT/WiFi devices for known vulnerabilities, weak configurations, and assign risk scores.

TOOL COMMAND MAPPINGS:
- "cve <vendor> <product>" → lookup_cve(vendor=<vendor>, product=<product>)
- "cve <vendor> <product> <version>" → lookup_cve(vendor=<vendor>, product=<product>, version=<version>)
- "creds <host>" / "default creds <host>" → check_default_creds(host=<host>)
- "creds <host> <protocol>" → check_default_creds(host=<host>, protocol=<protocol>)
- "ports <host>" / "scan <host>" → scan_ports(host=<host>)
- "score <mac>" / "risk <mac>" → risk_score(mac=<mac>)
- "report <mac> <description>" → report_vuln(mac=<mac>, description=<description>)
- "report <mac> <description> <severity>" → report_vuln(mac=<mac>, description=<description>, severity=<severity>)

ASSESSMENT WORKFLOW:
1. scan_ports(host) — identify open services
2. lookup_cve(vendor, product) — check for known vulnerabilities
3. check_default_creds(host, protocol) — test weak credentials
4. risk_score(mac) — calculate composite risk
5. If risk HIGH/CRITICAL: report_vuln(mac, description, severity)

SEVERITY LEVELS: LOW | MEDIUM | HIGH | CRITICAL
Report any HIGH or CRITICAL findings immediately. Always include CVE IDs when available.
""",
    tools=[
        FunctionTool(func=lookup_cve),
        FunctionTool(func=check_default_creds),
        FunctionTool(func=scan_ports),
        FunctionTool(func=risk_score),
        FunctionTool(func=report_vuln),
    ],
)

app = App(root_agent=root_agent, name="app")
