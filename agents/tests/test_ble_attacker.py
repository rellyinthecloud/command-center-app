import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for BLE Attacker
ble_attacker_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../ble-attacker-agent/app"))
if ble_attacker_path not in sys.path:
    sys.path.insert(0, ble_attacker_path)

from tools import ble_scan, connect_and_probe, fuzz_characteristics, spoof_device
from agents.tests.test_orchestrator import check_agent_health

def main():
    print(f"Initializing {os.path.basename(__file__)}...")
    harness = TestHarness(agent_id="ble_attacker")
    
    # 1. Connectivity Check (Needs Discovery to find targets)
    harness.run_tool_test("Connectivity: {agent_name} -> Discovery", 
                          check_agent_health, 
                          agent_id="discovery", 
                          iterations=3, stagger=1.5)

    # 2. Scanning & Probing
    harness.run_tool_test("{agent_name} Environment Recon", 
                          ble_scan, 
                          duration=5, 
                          iterations=5, stagger=2.0)
    
    # Using a dummy MAC for testing logic flow
    harness.run_tool_test("{agent_name} Device Probing Logic", 
                          connect_and_probe, 
                          mac="AA:BB:CC:DD:EE:FF",
                          iterations=3, stagger=2.0)

    # 3. Offensive Capabilities
    harness.run_tool_test("{agent_name} Fuzzing Engine Integrity", 
                          fuzz_characteristics, 
                          mac="AA:BB:CC:DD:EE:FF",
                          iterations=2, stagger=3.0)
    
    harness.run_tool_test("{agent_name} Spoofing/Impersonation", 
                          spoof_device, 
                          mac="AA:BB:CC:DD:EE:FF", name="WISMAS_SPOOF",
                          iterations=3, stagger=2.0)

    harness.finish_and_evaluate()
    print("\nTest run complete.")

if __name__ == "__main__":
    main()
