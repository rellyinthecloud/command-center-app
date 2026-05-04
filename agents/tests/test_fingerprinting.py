import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Fingerprinting
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../fingerprinting-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

from tools import lookup_oui, gatt_explore, fingerprint_device, get_device_info
from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="fingerprinting")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Discovery", 
                          check_agent_health, 
                          agent_id="discovery", 
                          iterations=3, stagger=1.0)

    # 2. Logic Tests
    harness.run_tool_test("{agent_name} OUI Database Lookup", 
                          lookup_oui, 
                          mac="00:11:22:33:44:55",
                          iterations=5, stagger=1.5)
    
    harness.run_tool_test("{agent_name} GATT Service Exploration", 
                          gatt_explore, 
                          mac="AA:BB:CC:DD:EE:FF",
                          iterations=3, stagger=2.0)

    harness.run_tool_test("{agent_name} Multi-Protocol Fingerprinting", 
                          fingerprint_device, 
                          mac="AA:BB:CC:DD:EE:FF",
                          iterations=3, stagger=2.0)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
