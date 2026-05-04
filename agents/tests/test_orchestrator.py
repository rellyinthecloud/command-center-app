import os
import sys
import time

# Add the project root to sys.path so we can import from agents
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import the test harness
from agents.tests.base_test import TestHarness

# Import the tools to test
orchestrator_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../security-orchestrator/app"))
if orchestrator_path not in sys.path:
    sys.path.insert(0, orchestrator_path)

from tools import (
    get_wireless_interfaces,
    check_all_agents,
    list_active_squads,
    check_agent_health,
    run_nmap_scan,
    AGENT_REGISTRY
)

def main():
    print("Initializing Security Orchestrator Test...")
    
    # This automatically starts the server if needed and opens the browser!
    harness = TestHarness(agent_id="security_orchestrator")
    
    # 1. Diagnostics
    harness.run_tool_test("Registry Load", lambda: {"registry_keys": list(AGENT_REGISTRY.keys())})
    time.sleep(0.5) # Slight delay for visual effect in UI
    
    harness.run_tool_test("Check All Agents Health", check_all_agents)
    time.sleep(0.5)
    
    harness.run_tool_test("Check Specific Agent (tooling)", check_agent_health, agent_id="tooling")
    time.sleep(0.5)
    
    # 2. Operational Tools
    harness.run_tool_test("Get Wireless Interfaces", get_wireless_interfaces)
    time.sleep(0.5)
    
    harness.run_tool_test("List Active Squads", list_active_squads)
    time.sleep(0.5)
    
    harness.run_tool_test("Nmap Ping Scan (localhost)", run_nmap_scan, target="127.0.0.1", profile="ping")
    
    # Run the AI QA evaluation on the results
    harness.finish_and_evaluate()
    
    print("\nTest run complete. Check your browser for the dashboard view!")

if __name__ == "__main__":
    main()
