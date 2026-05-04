import { motion } from 'framer-motion'
import type { DeviceRecord } from '../../types'
import RiskStrip from './RiskStrip'
import ProtocolIcon from './ProtocolIcon'
import DeviceNameMac from './DeviceNameMac'
import RssiLabel from './RssiLabel'
import TrustIcon from './TrustIcon'

export default function DeviceCard({ device, index, onClick }: { device: DeviceRecord; index: number; onClick: () => void }) {
  return (
    <motion.button layout initial={{ x: 10, opacity: 0 }} animate={{ x: 0, opacity: device.trusted ? 0.55 : 1 }}
      transition={{ delay: index * 0.02 }} onClick={onClick}
      className="flex items-center gap-4 px-5 py-4 text-left hover:bg-white/5 transition-colors border-b w-full"
      style={{ borderColor: 'var(--border)' }}>
      <RiskStrip riskLevel={device.risk_level} />
      <ProtocolIcon protocol={device.protocol} />
      <DeviceNameMac name={device.name} mac={device.mac} />
      <RssiLabel rssi={device.rssi} />
      <TrustIcon trusted={device.trusted} />
    </motion.button>
  )
}
