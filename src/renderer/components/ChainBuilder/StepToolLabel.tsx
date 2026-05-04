export default function StepToolLabel({ tool }: { tool: string }) {
  return <span className="mono flex-1 truncate font-semibold" style={{ color: 'var(--accent)', fontSize: '12px' }}>{tool}</span>
}
