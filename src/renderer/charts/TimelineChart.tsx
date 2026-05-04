import { useEffect, useRef, useState, useCallback } from 'react'
import * as d3 from 'd3'
import type { ScanLogLine } from '../types'

interface Props {
  logs: ScanLogLine[]
}

const LEVEL_COLORS: Record<string, string> = {
  info:    '#00ff9d',
  warning: '#ff9800',
  error:   '#f44336',
  debug:   '#4a6b60',
}

const ALL_AGENTS = [
  'security_orchestrator',
  'command_center',
  'environment_manager',
  'tooling',
  'security_forensics',
  'wireless_discovery',
  'offensive_scan_detector',
  'squad_manager',
]

const AGENT_LABELS: Record<string, string> = {
  'security_orchestrator':   'ORCHESTRATOR',
  'command_center':          'CMD CENTER',
  'environment_manager':     'ENV MANAGER',
  'tooling':                 'TOOLING',
  'security_forensics':      'FORENSICS',
  'wireless_discovery':      'DISCOVERY',
  'offensive_scan_detector': 'SCAN DETECT',
  'squad_manager':           'SQUAD MGR',
}

const MARGIN = { top: 16, right: 24, bottom: 36, left: 148 }

export default function TimelineChart({ logs }: Props) {
  const svgRef    = useRef<SVGSVGElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [dims, setDims] = useState({ w: 800, h: 600 })

  const observerCb = useCallback((entries: ResizeObserverEntry[]) => {
    const { width, height } = entries[0].contentRect
    setDims({ w: width, h: height })
  }, [])

  useEffect(() => {
    if (!containerRef.current) return
    const ro = new ResizeObserver(observerCb)
    ro.observe(containerRef.current)
    return () => ro.disconnect()
  }, [observerCb])

  useEffect(() => {
    if (!svgRef.current || logs.length === 0) return
    const { w, h } = dims
    const svg = d3.select(svgRef.current)
    svg.selectAll('*').remove()
    svg.attr('width', w).attr('height', h)

    const now = new Date()
    const minTime = d3.min(logs, (l) => new Date(l.timestamp)) ?? new Date(now.getTime() - 600_000)

    const x = d3.scaleTime().domain([minTime, now]).range([MARGIN.left, w - MARGIN.right])
    const y = d3.scaleBand()
      .domain(ALL_AGENTS)
      .range([MARGIN.top, h - MARGIN.bottom])
      .padding(0.28)

    const rowH = y.bandwidth()
    const g = svg.append('g')

    // Horizontal grid lines + row backgrounds
    ALL_AGENTS.forEach((agent, i) => {
      const yPos = y(agent) ?? 0
      g.append('rect')
        .attr('x', MARGIN.left)
        .attr('y', yPos)
        .attr('width', w - MARGIN.left - MARGIN.right)
        .attr('height', rowH)
        .attr('fill', i % 2 === 0 ? 'rgba(0,255,157,0.025)' : 'transparent')

      // Horizontal separator
      g.append('line')
        .attr('x1', MARGIN.left).attr('x2', w - MARGIN.right)
        .attr('y1', yPos + rowH).attr('y2', yPos + rowH)
        .attr('stroke', 'rgba(0,255,157,0.06)')
        .attr('stroke-width', 1)
    })

    // Vertical time grid lines
    const xTicks = x.ticks(8)
    xTicks.forEach((t) => {
      g.append('line')
        .attr('x1', x(t)).attr('x2', x(t))
        .attr('y1', MARGIN.top).attr('y2', h - MARGIN.bottom)
        .attr('stroke', 'rgba(0,255,157,0.07)')
        .attr('stroke-width', 1)
    })

    // X axis
    g.append('g')
      .attr('transform', `translate(0,${h - MARGIN.bottom})`)
      .call(
        d3.axisBottom(x)
          .ticks(8)
          .tickFormat((d) => d3.timeFormat('%H:%M:%S')(d as Date)),
      )
      .call((gx) => {
        gx.select('.domain').attr('stroke', 'rgba(0,255,157,0.2)')
        gx.selectAll('.tick line').attr('stroke', 'rgba(0,255,157,0.12)')
        gx.selectAll('.tick text')
          .attr('fill', '#7ba89a')
          .attr('font-family', 'Space Mono, monospace')
          .attr('font-size', 13)
      })

    // Y axis (agent labels)
    g.append('g')
      .attr('transform', `translate(${MARGIN.left},0)`)
      .call(d3.axisLeft(y).tickFormat((d) => AGENT_LABELS[d] ?? d.toUpperCase()))
      .call((gy) => {
        gy.select('.domain').remove()
        gy.selectAll('.tick line').remove()
        gy.selectAll('.tick text')
          .attr('fill', 'rgba(0,255,157,0.6)')
          .attr('font-family', 'Rajdhani, sans-serif')
          .attr('font-size', 14)
          .attr('font-weight', 700)
          .attr('x', -10)
          .attr('text-anchor', 'end')
      })

    // Event blocks — one rect per log entry on its agent row
    const relevantLogs = logs.filter((l) => ALL_AGENTS.includes(l.agent_id))
    const eventWidth = Math.max(60, (w - MARGIN.left - MARGIN.right) / 40)

    const events = g.selectAll('.event')
      .data(relevantLogs)
      .join('g')
      .attr('class', 'event')
      .attr('transform', (l) => {
        const xPos = x(new Date(l.timestamp))
        const yPos = y(l.agent_id) ?? 0
        return `translate(${xPos},${yPos})`
      })

    events.append('rect')
      .attr('width', eventWidth)
      .attr('height', rowH)
      .attr('rx', 3)
      .attr('fill', (l) => `${LEVEL_COLORS[l.level] ?? '#4a6b60'}20`)
      .attr('stroke', (l) => LEVEL_COLORS[l.level] ?? '#4a6b60')
      .attr('stroke-width', 1.5)
      .style('opacity', 0)
      .transition()
      .duration(350)
      .delay((_, i) => i * 8)
      .style('opacity', 1)

    events.append('text')
      .attr('x', 5)
      .attr('y', rowH * 0.64)
      .attr('fill', (l) => LEVEL_COLORS[l.level] ?? '#4a6b60')
      .attr('font-family', 'Space Mono, monospace')
      .attr('font-size', 11)
      .attr('clip-path', `inset(0 0 0 0)`)
      .text((l) => l.message.slice(0, Math.floor(eventWidth / 7)))

    // "NOW" cursor
    const nowX = x(now)
    g.append('line')
      .attr('x1', nowX).attr('x2', nowX)
      .attr('y1', MARGIN.top).attr('y2', h - MARGIN.bottom)
      .attr('stroke', 'rgba(0,255,157,0.7)')
      .attr('stroke-width', 1.5)
      .attr('stroke-dasharray', '5 3')

    g.append('text')
      .attr('x', nowX + 4)
      .attr('y', MARGIN.top + 4)
      .attr('fill', 'rgba(0,255,157,0.7)')
      .attr('font-family', 'Space Mono, monospace')
      .attr('font-size', 11)
      .text('NOW')

  }, [logs, dims])

  return (
    <div ref={containerRef} className="w-full h-full overflow-hidden">
      <svg ref={svgRef} />
    </div>
  )
}
