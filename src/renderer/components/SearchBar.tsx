import { Search, X } from 'lucide-react'
import { useState, useRef, useEffect } from 'react'

interface SearchBarProps {
  value: string
  onChange: (value: string) => void
  placeholder?: string
  className?: string
}

export default function SearchBar({ value, onChange, placeholder = 'Search...', className = '' }: SearchBarProps) {
  const inputRef = useRef<HTMLInputElement>(null)

  // Ctrl/Cmd+K to focus
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        inputRef.current?.focus()
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [])

  return (
    <div className={`relative flex items-center ${className}`}>
      <Search size={14} className="absolute left-3" style={{ color: 'var(--text-dim)' }} />
      <input
        ref={inputRef}
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="mono w-full pl-9 pr-8 py-2 rounded outline-none border transition-colors focus:border-[var(--accent)]"
        style={{
          background: 'var(--bg-elevated)',
          color: 'var(--text-primary)',
          borderColor: 'var(--border)',
          fontSize: '15px',
        }}
      />
      {value && (
        <button
          onClick={() => onChange('')}
          className="absolute right-3 hover:opacity-100 transition-opacity"
          style={{ color: 'var(--text-dim)' }}
        >
          <X size={14} />
        </button>
      )}
      <span
        className="absolute right-3 mono hidden md:block"
        style={{ color: 'var(--text-dim)', fontSize: '12px', pointerEvents: 'none' }}
      >
        {value ? '' : 'Ctrl+K'}
      </span>
    </div>
  )
}
