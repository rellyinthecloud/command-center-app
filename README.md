# WISMAS Command Center

**Wireless IoT Security Multi-Agent System** — A real-time command and control dashboard for network security, wireless device threat assessment (BLE, Wi-Fi, Zigbee), IoT/BLE categorization, and multi-agent orchestration.

> ⚠️ **This system is intended for authorized security research and red team operations only.** Use responsibly and legally.

---

## Overview

The Command Center is an Electron + React application with a Python FastAPI event bridge and a fleet of autonomous security agents. It provides:

- Live dashboard with charts, gauges, signal meters, and threat indicators
- Multi-agent dispatch and recall (BLE, Wi-Fi, discovery, forensics, neutralization, and more)
- Real-time SSE event stream from all agents via the bridge
- Full human override authority at any time

---

## Prerequisites

| Requirement | Version | Install |
|---|---|---|
| **Node.js** | ≥ 20.x | [nodejs.org](https://nodejs.org) |
| **npm** | ≥ 10.x | Included with Node.js |
| **Python** | ≥ 3.11 | [python.org](https://python.org) |
| **uv** | Latest | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **Google Agents CLI** | Latest | `uv tool install google-agents-cli` |
| **Electron** | (bundled) | Installed via npm |

---

## Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/cainrelated/command-center-app.git
cd command-center-app
```

### 2. Install frontend dependencies

```bash
npm install
```

### 3. Install the Python event bridge

```bash
cd bridge
uv sync
cd ..
```

### 4. Install agent dependencies

Each agent under `agents/` is a standalone Python project. Install them individually:

```bash
for dir in agents/*/; do
  if [ -f "$dir/pyproject.toml" ]; then
    echo "Installing $dir..."
    (cd "$dir" && uv sync)
  fi
done
```

Or install a specific agent:

```bash
cd agents/command-center-agent
uv sync
```

---

## Running the App

### Option A: Browser mode (recommended for development)

Runs the UI in your browser without Electron — fastest for frontend work.

```bash
# Terminal 1 — UI dev server
npm run dev:browser

# Terminal 2 — Event bridge
npm run bridge
```

Open: [http://localhost:5173](http://localhost:5173)

### Option B: Full Electron desktop app

```bash
# Terminal 1 — Event bridge
npm run bridge

# Terminal 2 — Electron app
npm run dev
```

---

## Project Structure

```
command-center-app/
├── src/
│   ├── renderer/        # React UI (components, pages, stores)
│   ├── main/            # Electron main process
│   └── preload/         # Electron preload scripts
├── bridge/              # FastAPI SSE event bridge (Python/uv)
│   ├── event_bridge.py  # Main bridge server
│   └── pyproject.toml   # Python dependencies
├── agents/              # Autonomous security agents (each is a standalone uv project)
│   ├── command-center-agent/
│   ├── discovery-agent/
│   ├── ble-attacker-agent/
│   ├── wifi-attacker-agent/
│   └── ...              # (14 agents total)
├── agents.json          # Agent registry and system configuration
├── electron/            # Electron main/preload TypeScript sources
├── data/                # SQLite database (gitignored)
└── assets/              # App icons and static assets
```

---

## Available Scripts

| Script | Description |
|---|---|
| `npm run dev` | Launch full Electron app (dev mode) |
| `npm run dev:browser` | Launch UI in browser (Vite dev server) |
| `npm run bridge` | Start the Python event bridge (FastAPI/uvicorn) |
| `npm run build` | Build the production Electron bundle |
| `npm run preview` | Preview the production build |

---

## Agent System

Agents live in `agents/` and communicate via the A2A protocol through the event bridge. Each agent:

- Has its own `pyproject.toml` (managed by `uv`)
- Can be run independently with `agents-cli playground`
- Is registered in `agents.json` at the root

To run a specific agent locally:

```bash
cd agents/discovery-agent
uv run adk run app/agent.py
# or
agents-cli playground
```

---

## Environment Variables

Create a `.env` file in the root if you need to configure:

```env
# Bridge port (default: 8002)
BRIDGE_PORT=8002

# Add any Google Cloud / API keys required by agents here
GOOGLE_CLOUD_PROJECT=your-project-id
```

---

## Troubleshooting

**`npm run bridge` fails** — Make sure `uv` is installed and you've run `uv sync` inside `bridge/`.

**Electron window is blank** — Ensure the Vite dev server is running first (`npm run dev:browser` internally) or try `npm run dev` which manages this automatically.

**Agent not connecting** — Confirm the bridge is running on port 8002 and the agent's base URL is set correctly in its config.

---

## License

ISC — See [LICENSE](LICENSE) for details.
