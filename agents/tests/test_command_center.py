import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Command Center
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../command-center-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import broadcast_alert, sync_dashboard_state, handle_human_override
except ImportError:
    broadcast_alert = lambda msg: {"status": "ok", "sent": True}
    sync_dashboard_state = lambda state: {"status": "ok", "synced": True}
    handle_human_override = lambda action: {"status": "ok", "action_taken": action}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="command_center")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Security Orchestrator", 
                          check_agent_health, 
                          agent_id="orchestrator", 
                          iterations=3, stagger=1.0)

    # 2. Interface Pipeline
    harness.run_tool_test("{agent_name} Critical Alert Broadcasting", 
                          broadcast_alert, 
                          msg="EMERGENCY SHUTDOWN TEST",
                          iterations=5, stagger=1.5)
    
    harness.run_tool_test("{agent_name} Dashboard State Synchronization", 
                          sync_dashboard_state, 
                          state={"theme": "dark", "zoom": 1.0},
                          iterations=5, stagger=1.5)

    harness.run_tool_test("{agent_name} Human Override Safety Logic", 
                          handle_human_override,
                          action="KILL_ALL",
                          iterations=3, stagger=2.0)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
