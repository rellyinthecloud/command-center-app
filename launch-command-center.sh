#!/usr/bin/env bash
# WISMAS Command Center launcher
# Starts the event bridge (restarting if stale) then opens the Electron UI.
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BRIDGE_DIR="$APP_DIR/bridge"
ELECTRON="$APP_DIR/node_modules/.bin/electron"
MAIN="$APP_DIR/out/main/index.js"
LOG_FILE="/tmp/wismas-bridge.log"

# ── Event bridge ─────────────────────────────────────────────────────────────

bridge_running() {
  curl -sf http://localhost:8002/health >/dev/null 2>&1
}

start_bridge() {
  echo "[WISMAS] Starting event bridge..." >> "$LOG_FILE"
  cd "$BRIDGE_DIR"
  nohup uv run uvicorn event_bridge:app \
    --host 0.0.0.0 --port 8002 \
    --log-level warning >> "$LOG_FILE" 2>&1 &
  # Wait up to 8 seconds for bridge to come up
  for i in $(seq 1 8); do
    sleep 1
    bridge_running && return 0
  done
  echo "[WISMAS] ERROR: event bridge failed to start" >> "$LOG_FILE"
  return 1
}

if bridge_running; then
  # Check it's our version (has /agents endpoint with 'running' field)
  has_running=$(curl -sf http://localhost:8002/agents 2>/dev/null | python3 -c \
    "import json,sys; a=json.load(sys.stdin); print('yes' if a and 'running' in a[0] else 'no')" 2>/dev/null || echo "no")
  if [ "$has_running" = "no" ]; then
    echo "[WISMAS] Restarting stale event bridge..." >> "$LOG_FILE"
    pkill -f "uvicorn event_bridge:app" 2>/dev/null || true
    sleep 1
    start_bridge
  fi
else
  start_bridge
fi

# ── Launch Electron ──────────────────────────────────────────────────────────

echo "[WISMAS] Launching Command Center UI..." >> "$LOG_FILE"
exec env ELECTRON_DISABLE_SANDBOX=1 "$ELECTRON" "$MAIN"
