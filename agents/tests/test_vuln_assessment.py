import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Vuln Assessment
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../vuln-assessment-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

from tools import lookup_cve, check_default_creds, scan_ports, risk_score
from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="vuln_assessment")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Fingerprinting", 
                          check_agent_health, 
                          agent_id="fingerprinting", 
                          iterations=3, stagger=1.0)

    # 2. Assessment Tools
    harness.run_tool_test("{agent_name} CVE Database Retrieval", 
                          lookup_cve, 
                          vendor="Cisco", product="IOS", version="12.4",
                          iterations=5, stagger=1.5)
    
    harness.run_tool_test("{agent_name} Credential Brute-Force Logic", 
                          check_default_creds, 
                          host="127.0.0.1", protocol="ssh",
                          iterations=3, stagger=2.0)

    harness.run_tool_test("{agent_name} Port Scanning Engine", 
                          scan_ports, 
                          host="127.0.0.1",
                          iterations=3, stagger=2.0)

    harness.run_tool_test("{agent_name} Risk Scoring Algorithm", 
                          risk_score, 
                          mac="AA:BB:CC:DD:EE:FF",
                          iterations=5, stagger=1.0)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
