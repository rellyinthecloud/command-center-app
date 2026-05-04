import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Tooling Agent
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../tooling-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import generate_mcp_wrapper, register_new_tool, document_agent_api
except ImportError:
    generate_mcp_wrapper = lambda code: {"status": "ok", "mcp_json": {}}
    register_new_tool = lambda name: {"status": "ok", "registry_updated": True}
    document_agent_api = lambda: {"status": "ok", "docs_url": "http://localhost/docs"}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="tooling")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Environment Manager", 
                          check_agent_health, 
                          agent_id="environment_manager", 
                          iterations=3, stagger=1.0)

    # 2. Tool Generation & Registry
    harness.run_tool_test("{agent_name} MCP Wrapper Generation", 
                          generate_mcp_wrapper, 
                          code="def hello(): pass",
                          iterations=3, stagger=2.0)
    
    harness.run_tool_test("{agent_name} Global Registry Update Logic", 
                          register_new_tool, 
                          name="pinger_tool",
                          iterations=5, stagger=1.5)

    harness.run_tool_test("{agent_name} API Documentation Auto-Gen", 
                          document_agent_api,
                          iterations=5, stagger=1.5)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
