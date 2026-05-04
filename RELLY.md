# RELLY.md - User Insights & System Preferences

*This document serves as a living record of Relly's design ideas, architectural preferences, and insights gathered throughout the WISMAS multi-agent project. The goal is to ensure the AI system continuously learns and aligns with Relly's unique engineering approach.*

## 🧠 Core Philosophy & Preferences

### 1. Zero-BS, Meaningful Testing
*   **Insight**: A test that returns a stub (e.g., "Agent not running") should *never* be marked as a PASS. It fundamentally violates the purpose of testing.
*   **Preference**: Strict validation. Tests must explicitly assert expected outcomes. If an agent or component cannot perform its actual intended function, the test must register as a `FAIL` or `WARN` with a clear explanation.

### 2. The "Blind Audit" Paradigm
*   **Insight**: To truly verify if an agent's code matches its intended design, the evaluator (AI) must review the code *blindly* without prior knowledge of what the agent is *supposed* to do. 
*   **Preference**: Use dual-pane architectures. On one side, display the hardcoded "Professed Logic" (the benchmark). On the other side, present an AI's unbiased analysis of the actual source code. This reveals discrepancies, hallucinations, and logic gaps instantly.

### 3. AI as a QA Engineer
*   **Insight**: Standard pass/fail metrics aren't enough. Testing frameworks should leverage local LLMs (like Qwen) to dynamically critique test results, provide contextual explanations, and suggest actionable code fixes.
*   **Preference**: Decouple contexts. Every time an LLM is queried for a new task (e.g., test evaluation vs. code auditing), its context must be strictly cleared, and it must be fed a highly tailored System Prompt specific to that exact task.

### 4. Modular, Composable UI (React + TSX)
*   **Insight**: "Modular and composable" means React and JSX/TSX. Native web components are too verbose when true component-driven architecture is desired.
*   **Preference**: Even auxiliary tools (like a Test Canvas) should be built with modern, typed frontend stacks (Vite + React + TSX) to ensure maintainability and a premium user experience.

### 5. Seamless Native Execution
*   **Insight**: Constantly switching to the terminal to check tests or run commands disrupts the flow.
*   **Preference**: Wrap workflows into native-feeling Electron applications that can automatically spawn processes, handle port management, and focus themselves to the foreground when needed.

---
*Document will be continuously updated as new workflows and preferences are established.*
