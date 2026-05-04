# Agent Testing Blueprint

## 🎯 Objective
To provide a structured, visually clear, and standardized testing mechanism for all agents within the WISMAS ecosystem. Tests must verify tool availability, skill functionality, A2A communication, and error handling without executing destructive actions on the live environment.

## 🏗️ Testing Architecture
1. **Tool Verification**: Every tool defined in the agent's `tools.py` must be executed (with mock or safe data) to verify it returns the expected data structures without syntax or runtime errors.
2. **Skill & Prompt Verification**: The agent's core model must be prompted to execute a simulated workflow based on its system instructions to ensure it selects the correct tools.
3. **Communication Check**: Test A2A endpoints, port bindings, and health checks for the given agent.
4. **Visual Display & Logging**: Tests must output a real-time terminal dashboard (screen) showing execution steps, `PASS`/`FAIL` status for each component, and a final summary report.

## 📋 Implementation Standard
- **Location**: All tests reside in `agents/tests/`.
- **Naming Convention**: `test_<agent_name>.py`.
- **Safety First**: Destructive tools (e.g., `deauth_client`, `run_bettercap_scan`) must be mocked or tested with safe parameters (e.g., `timeout=0`, dummy interfaces) to prevent accidental disruption.
- **Reporting**: Each test run must conclude with a clear breakdown of Total Tests, Passed, Failed, and Execution Time.
