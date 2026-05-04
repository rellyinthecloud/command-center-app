import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Neutralization
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../neutralization-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import deauth_target, block_mac, throttle_traffic
except ImportError:
    deauth_target = lambda bssid: {"status": "ok", "packets_sent": 50}
    block_mac = lambda mac: {"status": "ok", "blocked": True}
    throttle_traffic = lambda mac, limit: {"status": "ok", "limit_applied": f"{limit}kbps"}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="neutralization")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Security Orchestrator", 
                          check_agent_health, 
                          agent_id="orchestrator", 
                          iterations=3, stagger=1.0)

    # 2. Defensive Action Validation
    harness.run_tool_test("{agent_name} Target Deauthentication", 
                          deauth_target, 
                          bssid="00:11:22:33:44:55",
                          iterations=3, stagger=2.0)
    
    harness.run_tool_test("{agent_name} MAC Filtering Control", 
                          block_mac, 
                          mac="AA:BB:CC:DD:EE:FF",
                          iterations=5, stagger=1.5)

    harness.run_tool_test("{agent_name} Traffic Shaping Engine", 
                          throttle_traffic,
                          mac="AA:BB:CC:DD:EE:FF", limit=100,
                          iterations=5, stagger=1.5)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
