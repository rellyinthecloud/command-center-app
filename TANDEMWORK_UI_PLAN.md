# TANDEMWORK UI ENHANCEMENT PLAN — UI ONLY

## Status: UI Structure + Styling | Backend Wiring: Documented for Later

---

## Phase 1: Cleanup ✅ (Next)
- [ ] Move legacy files to `_legacy/`
  - `components/MissionControls.js` → `_legacy/MissionControls.js`
  - `components/TerminalComponent.js` → `_legacy/TerminalComponent.js`
  - `components/WindowControls.js` → `_legacy/WindowControls.js`
  - `index.html` (root) → `_legacy/index.html`
  - `main.js` (root) → `_legacy/main.js`
  - `electron/main.js` (if old) → check first

## Phase 2: Skeleton Screens ✅
- [ ] `components/skeletons/AgentStatusSkeleton.tsx`
- [ ] `components/skeletons/ThreatFeedSkeleton.tsx`
- [ ] `components/skeletons/DeviceInventorySkeleton.tsx`
- [ ] `components/skeletons/LiveOutputSkeleton.tsx`
- [ ] `components/skeletons/ForensicsSkeleton.tsx`
- [ ] Integrate into existing panels (conditional render when `isLoading`)

## Phase 3: Error Boundaries ✅
- [ ] `components/ErrorBoundary.tsx` — React class-based error boundary
- [ ] `components/ErrorFallback.tsx` — HUD-styled error display
- [ ] Wrap each view in App.tsx with ErrorBoundary

## Phase 4: Empty State Improvements ✅
- [ ] `components/EmptyState.tsx` — reusable empty state with icon, message, action
- [ ] Update NetworkTopology empty state
- [ ] Update MissionTimeline empty state
- [ ] Update ProximityHeatmap empty state
- [ ] Update DeviceInventoryPanel empty state

## Phase 5: Toast/Notification System 📝 (Documented for Later)
- [ ] `components/ToastContainer.tsx` — UI component
- [ ] `hooks/useToast.ts` — hook for managing toasts (UI only, no-op backend)
- [ ] Integrate into LiveOutputPanel (command sent toast)
- [ ] Integrate into DeviceDetailDrawer (trust toggled toast)
- [ ] **TODO**: Wire to actual SSE events for threat notifications
- [ ] **TODO**: Add sound alerts (configurable in Settings)

## Phase 6: Keyboard Shortcuts 📝 (Documented for Later)
- [ ] `hooks/useKeyboardShortcuts.ts` — central keyboard handler
- [ ] Escape → close drawer
- [ ] Ctrl/Cmd+K → focus command input
- [ ] Ctrl/Cmd+Shift+K → clear output
- [ ] Number keys 1-5 → switch views
- [ ] **TODO**: F5/Ctrl+R → refresh data (needs data refetch integration)

## Phase 7: Settings Panel ✅
- [ ] `views/Settings.tsx` — full settings UI
- [ ] Categories: General, Notifications, Network, Display, Shortcuts
- [ ] localStorage persistence for settings
- [ ] Integrate into NavBar (gear icon)

## Phase 8: Search & Filter ✅
- [ ] `components/SearchBar.tsx` — reusable search input
- [ ] DeviceInventoryPanel: search by name/MAC
- [ ] ThreatFeedPanel: filter by severity, search text
- [ ] AgentStatusPanel: filter by status

## Phase 9: Command History 📝 (Documented for Later)
- [ ] Store command history in localStorage
- [ ] Up/down arrow navigation in LiveOutputPanel
- [ ] **TODO**: Max history size configurable in Settings

## Phase 10: Settings Persistence ✅
- [ ] Extend Zustand store with settings slice
- [ ] localStorage sync on settings change
- [ ] Load settings on app mount

## Phase 11: Export UI (Buttons Only) 📝 (Documented for Later)
- [ ] Add export buttons to DeviceInventoryPanel (UI only)
- [ ] Add export buttons to ThreatFeedPanel (UI only)
- [ ] Add export buttons to MissionTimeline (UI only)
- [ ] **TODO**: Wire to `/export/devices`, `/export/threats` backend endpoints

## Phase 12: Performance Optimizations 📝 (Documented for Later)
- [ ] `react-window` virtualization for device lists (UI structure only)
- [ ] Memoize expensive renders with React.memo
- [ ] **TODO**: Actually implement virtualization when device counts grow

## Phase 13: Backend Endpoint Stubs 📝 (Documented for Later)
These endpoints need to be added to `event_bridge.py` when backend work begins:
- `POST /device/{mac}/isolate` — toggle isolation
- `POST /agent/{agent_id}/start` — start agent
- `POST /agent/{agent_id}/stop` — stop agent
- `GET /export/devices?format=csv|json` — export devices
- `GET /export/threats?format=csv|json` — export threats

---

## Files to Create

### New Components
```
src/renderer/components/
├── skeletons/
│   ├── AgentStatusSkeleton.tsx
│   ├── ThreatFeedSkeleton.tsx
│   ├── DeviceInventorySkeleton.tsx
│   ├── LiveOutputSkeleton.tsx
│   └── ForensicsSkeleton.tsx
├── EmptyState.tsx
├── ErrorBoundary.tsx
├── ErrorFallback.tsx
├── ToastContainer.tsx
└── SearchBar.tsx

src/renderer/hooks/
├── useKeyboardShortcuts.ts
└── useToast.ts

src/renderer/views/
└── Settings.tsx
```

### Modified Files
```
src/renderer/App.tsx — add error boundaries, settings route
src/renderer/store/useAppStore.ts — add settings slice
src/renderer/components/NavBar.tsx — add settings link
src/renderer/components/AgentStatusPanel.tsx — add skeleton, search
src/renderer/components/ThreatFeedPanel.tsx — add skeleton, filter
src/renderer/components/DeviceInventoryPanel.tsx — add skeleton, search
src/renderer/components/LiveOutputPanel.tsx — add skeleton, command history
src/renderer/components/DeviceDetailDrawer.tsx — add loading states
src/renderer/views/Forensics.tsx — add skeleton
src/renderer/views/NetworkTopology.tsx — improve empty state
src/renderer/views/MissionTimeline.tsx — improve empty state
src/renderer/views/ProximityHeatmap.tsx — improve empty state
```

## Notes for Later Backend Wiring

### Toast System
When SSE receives a CRITICAL threat, the toast system should:
1. Show a persistent toast with threat details
2. Play a sound if notifications are enabled
3. Flash the taskbar icon (Electron API: `win.flashFrame(true)`)
4. Show a badge count in the NavBar

### Keyboard Shortcuts
- F5/Cmd+R should trigger data refetch across all active queries
- Consider adding debounce to prevent rapid-fire refetching

### Export Functionality
Export buttons should:
1. Show a format selector dropdown (CSV/JSON)
2. Show a date range picker for time-bounded exports
3. Trigger download with proper filename (`wismas-devices-YYYY-MM-DD.json`)

### Agent Control
Start/Stop buttons in AgentStatusPanel should:
1. Show a confirmation modal before stopping
2. Show loading state while action is in progress
3. Auto-refresh agent status after action completes

### Trust/Isolate Actions
When user clicks trust/isolate:
1. Show confirmation modal
2. Optimistically update UI (show loading state on button)
3. On success: show toast, update device list
4. On error: show error toast, revert optimistic update
