import { motion, AnimatePresence } from 'framer-motion'
import { useState, useEffect } from 'react'
import { useInterfaces, useScanStatus, useScanTypes, useStartScan, useAgents } from '../../api/eventBridge'
import { useAppStore } from '../../store/useAppStore'
import type { ScanParam } from '../../types'
import { SCAN_UI } from './constants'
import ScannerHeader from './ScannerHeader'
import ScanTypePill from './ScanTypePill'
import ParamInterface from './ParamInterface'
import ParamDuration from './ParamDuration'
import ParamTarget from './ParamTarget'
import ParamNmapProfile from './ParamNmapProfile'
import ParamBettercapPreset from './ParamBettercapPreset'
import ParamCaptureFilter from './ParamCaptureFilter'
import AddToChainButton from './AddToChainButton'
import StartScanButton from './StartScanButton'
import AgentOfflineWarning from './AgentOfflineWarning'
import ActiveScanBadge from './ActiveScanBadge'

interface ScannerControlProps {
  onAddToChain?: (step: { agent_id: string; tool: string; params: Record<string, string>; prompt: string }) => void
}

export default function ScannerControl({ onAddToChain }: ScannerControlProps) {
  const { data: scanTypesData } = useScanTypes()
  const { data: ifaceData } = useInterfaces()
  const { data: scanStatus } = useScanStatus()
  const { data: agents = [] } = useAgents()
  const { mutate: startScan, isPending } = useStartScan()
  const { clearLiveOutput } = useAppStore()

  const [selected, setSelected] = useState('wifi')
  const [iface, setIface] = useState('wlan0')
  const [duration, setDuration] = useState(15)
  const [target, setTarget] = useState('192.168.1.0/24')
  const [nmapProfile, setNmapProfile] = useState('quick')
  const [bettercapPreset, setBettercapPreset] = useState('recon')
  const [captureFilter, setCaptureFilter] = useState('')
  const [expanded, setExpanded] = useState(true)

  const scanTypes = scanTypesData?.types ?? []
  const agentMap = Object.fromEntries(agents.map((a) => [a.agent_id, a]))
  const interfaces = ifaceData?.interfaces ?? []
  const wirelessIfaces = interfaces.filter((i) => i.wireless)

  const def = scanTypes.find((d) => d.type === selected)
  const agentOnline = def ? agentMap[def.agent_id]?.status === 'healthy' : false
  const activeScans = scanStatus?.scans.filter((s) => s.status === 'running') ?? []
  const isRunning = activeScans.length > 0
  const ui = def ? (SCAN_UI[def.type] ?? { color: 'var(--accent)' }) : { color: 'var(--accent)' }

  useEffect(() => {
    if (scanTypes.length > 0 && !scanTypes.find((d) => d.type === selected)) setSelected(scanTypes[0].type)
  }, [scanTypes])

  const buildParams = () => ({ interface: iface, duration: String(duration), target, nmap_profile: nmapProfile, bettercap_preset: bettercapPreset, capture_filter: captureFilter })
  const buildPrompt = () => {
    if (!def) return ''
    const params = buildParams()
    return [def.type, ...def.params.filter((p) => params[p as keyof typeof params]).map((p) => `${p}=${params[p as keyof typeof params]}`)].join(' ')
  }

  const handleStart = () => {
    if (!def) return
    clearLiveOutput()
    startScan({ type: def.type as any, interface: iface, duration, target, nmap_profile: nmapProfile, bettercap_preset: bettercapPreset, capture_filter: captureFilter })
  }

  const handleAddToChain = () => {
    if (!def || !onAddToChain) return
    onAddToChain({ agent_id: def.agent_id, tool: def.type, params: buildParams(), prompt: buildPrompt() })
  }

  const ifaceList = def?.needs_monitor ? interfaces : (wirelessIfaces.length > 0 ? wirelessIfaces : interfaces)

  const renderParam = (param: ScanParam) => {
    switch (param) {
      case 'interface':         return <ParamInterface key="interface" value={iface} onChange={setIface} ifaces={ifaceList} />
      case 'duration':          return <ParamDuration key="duration" value={duration} onChange={setDuration} />
      case 'target':            return <ParamTarget key="target" value={target} onChange={setTarget} />
      case 'nmap_profile':      return <ParamNmapProfile key="nmap_profile" value={nmapProfile} onChange={setNmapProfile} />
      case 'bettercap_preset':  return <ParamBettercapPreset key="bettercap_preset" value={bettercapPreset} onChange={setBettercapPreset} />
      case 'capture_filter':    return <ParamCaptureFilter key="capture_filter" value={captureFilter} onChange={setCaptureFilter} />
      default: return null
    }
  }

  return (
    <div className="hud-panel flex flex-col flex-shrink-0 overflow-hidden">
      <ScannerHeader isRunning={isRunning} runningCount={scanStatus?.running_count ?? 0} expanded={expanded} onToggle={() => setExpanded(!expanded)} />
      <AnimatePresence initial={false}>
        {expanded && (
          <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.2 }} className="overflow-hidden">
            <div className="p-3 flex flex-col gap-3">
              <div className="flex flex-wrap gap-1.5">
                {scanTypes.map((d) => (
                  <ScanTypePill key={d.type} def={d} selected={selected === d.type}
                    available={agentMap[d.agent_id]?.status === 'healthy' || agentMap[d.agent_id]?.status === 'configured'}
                    onClick={() => setSelected(d.type)} />
                ))}
              </div>
              {def && (
                <div className="flex items-end gap-3 flex-wrap">
                  {def.params.map(renderParam)}
                  <div className="flex items-center gap-2 ml-auto">
                    {onAddToChain && <AddToChainButton onClick={handleAddToChain} disabled={!def} />}
                    <StartScanButton isPending={isPending} color={ui.color} disabled={isPending} onClick={handleStart} />
                  </div>
                </div>
              )}
              {def && !agentOnline && <AgentOfflineWarning agentId={def.agent_id} />}
              {activeScans.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {activeScans.map((s) => <ActiveScanBadge key={s.scan_id} scan={s} />)}
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
