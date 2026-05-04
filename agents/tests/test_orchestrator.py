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
    print(f"Initializing {os.path.basename(__file__)}...")
    
    harness = TestHarness(agent_id="orchestrator")
    
    # 1. Self-Diagnosis & Tooling
    harness.run_tool_test("{agent_name} Registry Integrity", 
                          lambda: {"registry_keys": list(AGENT_REGISTRY.keys())}, 
                          iterations=5, stagger=1.5)
    
    harness.run_tool_test("{agent_name} Internal Health Check", 
                          check_all_agents, 
                          iterations=5, stagger=1.5)
    
    # 2. Peer Agent Connectivity (Cross-Agent Logic)
    # Orchestrator must be able to reach these core agents
    for peer in ["discovery", "squad_manager", "tooling"]:
        harness.run_tool_test(f"Connectivity: {{agent_name}} -> {peer.replace('_', ' ').title()}", 
                              check_agent_health, 
                              agent_id=peer, 
                              iterations=3, stagger=1.5)
    
    # 3. Operational Capability
    harness.run_tool_test("{agent_name} Wireless Interface Access", 
                          get_wireless_interfaces, 
                          iterations=5, stagger=1.5)
    
    harness.run_tool_test("{agent_name} Squad Listing Capability", 
                          list_active_squads, 
                          iterations=5, stagger=1.5)
    
    harness.run_tool_test("{agent_name} Network Probing (Nmap)", 
                          run_nmap_scan, 
                          target="127.0.0.1", profile="ping",
                          iterations=3, stagger=1.5)
    
    # Final AI Evaluation and Total Accuracy
    harness.finish_and_evaluate()
    
    print("\nTest run complete.")

if __name__ == "__main__":
    main()
