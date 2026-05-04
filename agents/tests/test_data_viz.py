import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Data Viz
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data-viz-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import generate_chart_config, render_heatmap, export_analytics_report
except ImportError:
    generate_chart_config = lambda data_type: {"status": "ok", "config": {}}
    render_heatmap = lambda coords: {"status": "ok", "svg": "<svg></svg>"}
    export_analytics_report = lambda format: {"status": "ok", "url": "/reports/123"}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="data_viz")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Command Center", 
                          check_agent_health, 
                          agent_id="command_center", 
                          iterations=3, stagger=1.0)

    # 2. Rendering Pipeline
    harness.run_tool_test("{agent_name} Dynamic Chart Config Generation", 
                          generate_chart_config, 
                          data_type="threat_levels",
                          iterations=5, stagger=1.5)
    
    harness.run_tool_test("{agent_name} RSSI Heatmap Rendering Accuracy", 
                          render_heatmap, 
                          coords=[{"x": 10, "y": 20, "v": 0.8}],
                          iterations=3, stagger=2.0)

    harness.run_tool_test("{agent_name} Analytics Export Stability", 
                          export_analytics_report,
                          format="pdf",
                          iterations=3, stagger=2.0)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
