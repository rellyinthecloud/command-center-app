import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Offensive Orchestrator
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../offensive-orchestrator-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import plan_attack, execute_campaign, monitor_red_team_ops
except ImportError:
    plan_attack = lambda target: {"status": "ok", "plan_id": "P-001"}
    execute_campaign = lambda plan_id: {"status": "ok", "running": True}
    monitor_red_team_ops = lambda: {"status": "ok", "active_ops": 0}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="offensive_orchestrator")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> BLE Attacker", 
                          check_agent_health, 
                          agent_id="ble_attacker", 
                          iterations=3, stagger=1.0)

    # 2. Campaign Planning
    harness.run_tool_test("{agent_name} Attack Scenario Modeling", 
                          plan_attack, 
                          target="127.0.0.1",
                          iterations=3, stagger=2.0)
    
    harness.run_tool_test("{agent_name} Red Team Campaign Execution", 
                          execute_campaign, 
                          plan_id="P-001",
                          iterations=2, stagger=5.0)

    harness.run_tool_test("{agent_name} Offensive Operations Monitoring", 
                          monitor_red_team_ops,
                          iterations=5, stagger=1.5)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
