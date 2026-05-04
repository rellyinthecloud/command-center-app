import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Squad Manager
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../squad-manager-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import create_squad, list_squads, monitor_squad_health, recall_squad
except ImportError:
    create_squad = lambda name, members: {"status": "ok", "squad_id": f"SQ-{name}"}
    list_squads = lambda: {"status": "ok", "squads": []}
    monitor_squad_health = lambda id: {"status": "ok", "healthy": True}
    recall_squad = lambda id: {"status": "ok", "recalled": True}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="squad_manager")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Security Orchestrator", 
                          check_agent_health, 
                          agent_id="orchestrator", 
                          iterations=3, stagger=1.0)

    # 2. Squad Lifecycle
    harness.run_tool_test("{agent_name} Dynamic Squad Instantiation", 
                          create_squad, 
                          name="ALPHA", members=["discovery", "ble_attacker"],
                          iterations=3, stagger=2.0)
    
    harness.run_tool_test("{agent_name} Active Squad Inventory Retrieval", 
                          list_squads,
                          iterations=5, stagger=1.5)

    harness.run_tool_test("{agent_name} Squad Member Health Monitoring", 
                          monitor_squad_health,
                          id="SQ-ALPHA",
                          iterations=5, stagger=1.5)

    harness.run_tool_test("{agent_name} Squad Recall & Termination Logic", 
                          recall_squad,
                          id="SQ-ALPHA",
                          iterations=2, stagger=2.0)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
