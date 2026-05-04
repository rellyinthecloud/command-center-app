import { motion } from 'framer-motion'
import {
  Settings as SettingsIcon,
  Bell,
  Wifi,
  Monitor,
  Keyboard,
  RotateCcw,
  ChevronRight,
} from 'lucide-react'
import { useRef, useState } from 'react'
import { useAppStore } from '../store/useAppStore'

type SectionId = 'general' | 'network' | 'display' | 'shortcuts' | 'notifications'

const SECTIONS: { id: SectionId; label: string; icon: React.ReactNode }[] = [
  { id: 'general',       label: 'General',       icon: <SettingsIcon size={16} /> },
  { id: 'network',       label: 'Network',       icon: <Wifi size={16} /> },
  { id: 'display',       label: 'Display',       icon: <Monitor size={16} /> },
  { id: 'notifications', label: 'Notifications', icon: <Bell size={16} /> },
  { id: 'shortcuts',     label: 'Shortcuts',     icon: <Keyboard size={16} /> },
]

export default function Settings() {
  const { settings, updateSettings, resetSettings } = useAppStore()
  const [activeSection, setActiveSection] = useState<SectionId>('general')
  const sectionRefs = useRef<Partial<Record<SectionId, HTMLDivElement | null>>>({})

  const scrollTo = (id: SectionId) => {
    setActiveSection(id)
    sectionRefs.current[id]?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex flex-col h-full p-5 gap-4"
    >
      {/* Header */}
      <div
        className="flex items-center gap-3 flex-shrink-0"
        style={{ borderBottom: '1px solid var(--border)', paddingBottom: '14px' }}
      >
        <SettingsIcon size={18} style={{ color: 'var(--accent)' }} />
        <span
          className="font-bold tracking-widest uppercase"
          style={{ color: 'var(--accent)', fontSize: '22px', fontFamily: 'var(--font-display)' }}
        >
          System Settings
        </span>
        <div className="flex-1" />
        <motion.button
          whileHover={{ scale: 1.04 }}
          whileTap={{ scale: 0.97 }}
          onClick={resetSettings}
          className="flex items-center gap-2 px-4 py-2 rounded font-semibold tracking-wide"
          style={{
            background: 'var(--accent-muted)',
            color: 'var(--accent)',
            border: '1px solid var(--border-bright)',
            fontSize: '15px',
          }}
        >
          <RotateCcw size={14} />
          Reset Defaults
        </motion.button>
      </div>

      {/* Settings grid */}
      <div className="flex gap-4 flex-1 min-h-0">
        {/* Sidebar */}
        <div className="w-64 flex-shrink-0 flex flex-col gap-2">
          {SECTIONS.map((section) => {
            const isActive = activeSection === section.id
            return (
              <button
                key={section.id}
                onClick={() => scrollTo(section.id)}
                className="flex items-center gap-3 px-4 py-3 rounded text-left font-semibold tracking-wide transition-colors"
                style={{
                  background: isActive ? 'var(--accent-muted)' : 'var(--bg-elevated)',
                  color: isActive ? 'var(--accent)' : 'var(--text-secondary)',
                  border: isActive ? '1px solid var(--border-bright)' : '1px solid var(--border)',
                  fontSize: '15px',
                }}
              >
                <span style={{ color: isActive ? 'var(--accent)' : 'var(--text-dim)' }}>{section.icon}</span>
                {section.label}
                <ChevronRight size={14} className="ml-auto" style={{ color: isActive ? 'var(--accent)' : 'var(--text-dim)' }} />
              </button>
            )
          })}
        </div>

        {/* Main settings area */}
        <div className="flex-1 flex flex-col gap-4 overflow-y-auto">
          {/* General */}
          <div ref={(el) => { sectionRefs.current.general = el }}>
            <SettingSection title="General">
              <SettingRow label="Auto-refresh interval" desc="How often data refreshes (seconds)">
                <NumberInput
                  value={settings.autoRefreshInterval}
                  onChange={(v) => updateSettings({ autoRefreshInterval: v })}
                  min={1} max={60}
                />
              </SettingRow>
              <SettingRow label="Max log lines" desc="Maximum lines to keep in memory">
                <NumberInput
                  value={settings.maxLogLines}
                  onChange={(v) => updateSettings({ maxLogLines: v })}
                  min={100} max={10000}
                />
              </SettingRow>
            </SettingSection>
          </div>

          {/* Network */}
          <div ref={(el) => { sectionRefs.current.network = el }}>
            <SettingSection title="Network">
              <SettingRow label="Event Bridge URL" desc="Backend connection endpoint">
                <TextInput
                  value={settings.eventBridgeUrl}
                  onChange={(v) => updateSettings({ eventBridgeUrl: v })}
                />
              </SettingRow>
              <SettingRow label="Connection timeout" desc="Timeout in seconds">
                <NumberInput
                  value={settings.connectionTimeout}
                  onChange={(v) => updateSettings({ connectionTimeout: v })}
                  min={5} max={120}
                />
              </SettingRow>
            </SettingSection>
          </div>

          {/* Display */}
          <div ref={(el) => { sectionRefs.current.display = el }}>
            <SettingSection title="Display">
              <SettingRow label="Font size scale" desc="Adjust interface text size">
                <RangeInput
                  value={settings.fontSizeScale}
                  onChange={(v) => updateSettings({ fontSizeScale: v })}
                  min={0.8} max={1.4} step={0.05}
                />
              </SettingRow>
              <SettingRow label="Scanlines" desc="CRT scanline overlay effect">
                <Toggle
                  value={settings.scanlinesEnabled}
                  onChange={(v) => updateSettings({ scanlinesEnabled: v })}
                />
              </SettingRow>
              <SettingRow label="HUD corners" desc="Corner accent decorations on panels">
                <Toggle
                  value={settings.hudCornersEnabled}
                  onChange={(v) => updateSettings({ hudCornersEnabled: v })}
                />
              </SettingRow>
            </SettingSection>
          </div>

          {/* Notifications */}
          <div ref={(el) => { sectionRefs.current.notifications = el }}>
            <SettingSection title="Notifications">
              <SettingRow label="Enable toasts" desc="Show notification popups">
                <Toggle
                  value={settings.notificationsEnabled}
                  onChange={(v) => updateSettings({ notificationsEnabled: v })}
                />
              </SettingRow>
              <SettingRow label="Sound alerts" desc="Play sound on critical threats">
                <Toggle
                  value={settings.soundAlertsEnabled}
                  onChange={(v) => updateSettings({ soundAlertsEnabled: v })}
                />
              </SettingRow>
              <SettingRow label="Toast duration" desc="How long toasts stay visible (ms)">
                <NumberInput
                  value={settings.toastDuration}
                  onChange={(v) => updateSettings({ toastDuration: v })}
                  min={1000} max={10000} step={500}
                />
              </SettingRow>
            </SettingSection>
          </div>

          {/* Shortcuts */}
          <div ref={(el) => { sectionRefs.current.shortcuts = el }}>
            <SettingSection title="Keyboard Shortcuts">
              <ShortcutRow keys={['Esc']} desc="Close device detail drawer" />
              <ShortcutRow keys={['Ctrl', 'K']} desc="Focus command input" />
              <ShortcutRow keys={['Ctrl', 'Shift', 'K']} desc="Clear mission output" />
              <ShortcutRow keys={['F5']} desc="Refresh all data" />
              <ShortcutRow keys={['1–5']} desc="Switch between views" />
            </SettingSection>
          </div>
        </div>
      </div>
    </motion.div>
  )
}

/* ── Sub-components ──────────────────────────────── */

function SettingSection({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="hud-panel flex flex-col gap-1"
      style={{ padding: '20px' }}
    >
      <span
        className="font-bold tracking-widest uppercase mb-4"
        style={{ color: 'var(--accent)', fontSize: '18px' }}
      >
        {title}
      </span>
      {children}
    </motion.div>
  )
}

function SettingRow({ label, desc, children }: { label: string; desc?: string; children: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between py-3 border-b" style={{ borderColor: 'var(--border)' }}>
      <div className="flex flex-col gap-0.5">
        <span className="font-semibold" style={{ color: 'var(--text-primary)', fontSize: '16px' }}>{label}</span>
        {desc && (
          <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '14px' }}>{desc}</span>
        )}
      </div>
      <div className="flex-shrink-0">{children}</div>
    </div>
  )
}

function NumberInput({ value, onChange, min = 0, max = 100, step = 1 }: {
  value: number; onChange: (v: number) => void; min?: number; max?: number; step?: number
}) {
  return (
    <input
      type="number"
      value={value}
      min={min} max={max} step={step}
      onChange={(e) => onChange(Number(e.target.value))}
      className="mono px-3 py-2 rounded outline-none border text-right w-24"
      style={{
        background: 'var(--bg-elevated)',
        color: 'var(--text-primary)',
        borderColor: 'var(--border)',
        fontSize: '15px',
      }}
    />
  )
}

function TextInput({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <input
      type="text"
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="mono px-3 py-2 rounded outline-none border"
      style={{
        background: 'var(--bg-elevated)',
        color: 'var(--text-primary)',
        borderColor: 'var(--border)',
        fontSize: '15px',
        minWidth: '240px',
      }}
    />
  )
}

function RangeInput({ value, onChange, min = 0, max = 1, step = 0.05 }: {
  value: number; onChange: (v: number) => void; min?: number; max?: number; step?: number
}) {
  return (
    <div className="flex items-center gap-3">
      <input
        type="range"
        min={min} max={max} step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-32 accent-[var(--accent)]"
        style={{ accentColor: 'var(--accent)' }}
      />
      <span className="mono w-12 text-right" style={{ color: 'var(--accent)', fontSize: '15px' }}>
        {value.toFixed(2)}x
      </span>
    </div>
  )
}

function Toggle({ value, onChange }: { value: boolean; onChange: (v: boolean) => void }) {
  return (
    <button
      onClick={() => onChange(!value)}
      className="relative w-12 h-6 rounded-full transition-colors"
      style={{
        background: value ? 'var(--accent)' : 'var(--bg-elevated)',
        border: `1px solid ${value ? 'var(--accent)' : 'var(--border)'}`,
      }}
    >
      <motion.div
        animate={{ x: value ? 24 : 2 }}
        transition={{ type: 'spring', stiffness: 500, damping: 30 }}
        className="absolute top-0.5 w-5 h-5 rounded-full"
        style={{
          background: value ? 'var(--bg-base)' : 'var(--text-dim)',
          boxShadow: value ? '0 0 8px rgba(0,255,157,0.4)' : 'none',
        }}
      />
    </button>
  )
}

function ShortcutRow({ keys, desc }: { keys: string[]; desc: string }) {
  return (
    <div className="flex items-center justify-between py-2.5 border-b" style={{ borderColor: 'var(--border)' }}>
      <div className="flex items-center gap-1.5">
        {keys.map((k, i) => (
          <span key={i} className="flex items-center">
            <span
              className="mono px-2 py-1 rounded font-bold"
              style={{
                background: 'var(--bg-elevated)',
                color: 'var(--accent)',
                border: '1px solid var(--border-bright)',
                fontSize: '13px',
                minWidth: '28px',
                textAlign: 'center',
              }}
            >
              {k}
            </span>
            {i < keys.length - 1 && (
              <span className="mx-0.5" style={{ color: 'var(--text-dim)' }}>+</span>
            )}
          </span>
        ))}
      </div>
      <span style={{ color: 'var(--text-secondary)', fontSize: '15px' }}>{desc}</span>
    </div>
  )
}
