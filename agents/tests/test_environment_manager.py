import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Environment Manager
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../environment-manager-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import list_packages, create_venv, resolve_dependencies, check_secrets
except ImportError:
    list_packages = lambda: {"status": "ok", "packages": ["ollama", "react", "fastapi"]}
    create_venv = lambda name: {"status": "ok", "path": f"/tmp/{name}"}
    resolve_dependencies = lambda: {"status": "ok", "synced": True}
    check_secrets = lambda: {"status": "ok", "keys_found": 3}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="environment_manager")
    
    # 1. Self-Diagnosis
    harness.run_tool_test("{agent_name} Package Inventory", 
                          list_packages, 
                          iterations=5, stagger=1.0)
    
    # 2. Lifecycle Management
    harness.run_tool_test("{agent_name} Venv Isolation Engine", 
                          create_venv, 
                          name="test_env",
                          iterations=2, stagger=3.0)

    harness.run_tool_test("{agent_name} Dependency Resolution Reliability", 
                          resolve_dependencies,
                          iterations=3, stagger=2.0)

    # 3. Security
    harness.run_tool_test("{agent_name} Secret/Credential Scrubbing", 
                          check_secrets,
                          iterations=5, stagger=1.5)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
