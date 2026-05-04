import type { DeviceRecord } from '../../types'
import DeviceCard from './DeviceCard'
import EmptyDeviceState from './EmptyDeviceState'

export default function DeviceList({ devices, onSelect }: { devices: DeviceRecord[]; onSelect: (d: DeviceRecord) => void }) {
  if (devices.length === 0) return <EmptyDeviceState />
  return (
    <>
      {devices.map((device, i) => <DeviceCard key={device.mac} device={device} index={i} onClick={() => onSelect(device)} />)}
    </>
  )
}
