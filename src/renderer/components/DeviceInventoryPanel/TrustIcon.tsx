import { Shield, ShieldOff } from 'lucide-react'

export default function TrustIcon({ trusted }: { trusted: boolean }) {
  return trusted
    ? <Shield size={14} style={{ color: 'var(--risk-low)', flexShrink: 0 }} />
    : <ShieldOff size={14} style={{ color: 'var(--text-dim)', flexShrink: 0 }} />
}
