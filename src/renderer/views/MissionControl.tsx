import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ShieldAlert, HardDrive } from 'lucide-react'
import KPIBar from '../components/KPIBar'
import AgentGrid from '../components/AgentGrid'
import ScannerControl from '../components/ScannerControl'
import CommandHQ from '../components/CommandHQ'
import DataVizPanel from '../components/DataVizPanel'
import ThreatFeedPanel from '../components/ThreatFeedPanel'
import DeviceInventoryPanel from '../components/DeviceInventoryPanel'
import DeviceDetailDrawer from '../components/DeviceDetailDrawer'
import type { ChainStep } from '../components/ChainBuilder'

type RightTab = 'threats' | 'devices' | 'viz'

const RIGHT_TABS: { id: RightTab; label: string; icon: React.ReactNode }[] = [
  { id: 'threats', label: 'Threats', icon: <ShieldAlert size={13} /> },
  { id: 'devices', label: 'Devices', icon: <HardDrive size={13} /> },
  { id: 'viz', label: 'Intel', icon: <span style={{ fontSize: '13px' }}>◈</span> },
]

export default function MissionControl() {
  const [rightTab, setRightTab] = useState<RightTab>('threats')
  // Chain state lives here so Scanner and CommandHQ can both add steps
  const [chainSteps, setChainSteps] = useState<ChainStep[]>([])

  const addToChain = (step: { agent_id: string; tool: string; params: Record<string, string>; prompt: string }) => {
    setChainSteps((prev) => [...prev, { ...step, on_failure: 'escalate' }])
  }

  return (
    <div className="flex flex-col h-full overflow-hidden">
      {/* System vitals — always visible compact strip */}
      <KPIBar />

      {/* Main three-column layout */}
      <div className="flex flex-1 min-h-0 overflow-hidden">

        {/* Left — Agent Grid */}
        <div
          className="flex-shrink-0 border-r flex flex-col overflow-hidden"
          style={{ width: '300px', borderColor: 'var(--border)' }}
        >
          <AgentGrid />
        </div>

        {/* Center — Scanner + Command HQ */}
        <div className="flex flex-col flex-1 min-h-0 min-w-0 overflow-hidden">
          <div className="flex-shrink-0 border-b" style={{ borderColor: 'var(--border)' }}>
            <ScannerControl onAddToChain={addToChain} />
          </div>
          <div className="flex-1 min-h-0 overflow-hidden">
            <CommandHQ chainSteps={chainSteps} onChainStepsChange={setChainSteps} />
          </div>
        </div>

        {/* Right — Threats / Devices / Intel tabs */}
        <div
          className="flex-shrink-0 border-l flex flex-col overflow-hidden"
          style={{ width: '320px', borderColor: 'var(--border)' }}
        >
          <div className="flex border-b flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
            {RIGHT_TABS.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setRightTab(tab.id)}
                className="flex-1 flex items-center justify-center gap-1.5 py-2.5 font-semibold tracking-wider uppercase transition-colors"
                style={{
                  color: rightTab === tab.id ? 'var(--accent)' : 'var(--text-dim)',
                  borderBottom: rightTab === tab.id ? '2px solid var(--accent)' : '2px solid transparent',
                  fontSize: '13px',
                }}
              >
                {tab.icon}
                {tab.label}
              </button>
            ))}
          </div>

          <div className="flex-1 min-h-0 overflow-hidden">
            <AnimatePresence mode="wait">
              {rightTab === 'threats' && (
                <motion.div key="threats" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.15 }} className="h-full overflow-hidden">
                  <ThreatFeedPanel />
                </motion.div>
              )}
              {rightTab === 'devices' && (
                <motion.div key="devices" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.15 }} className="h-full overflow-hidden">
                  <DeviceInventoryPanel />
                </motion.div>
              )}
              {rightTab === 'viz' && (
                <motion.div key="viz" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.15 }} className="overflow-y-auto h-full p-3">
                  <DataVizPanel />
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </div>

      <DeviceDetailDrawer />
    </div>
  )
}
