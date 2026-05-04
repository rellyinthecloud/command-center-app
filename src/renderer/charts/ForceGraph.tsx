import { useEffect, useRef, useState, useCallback } from 'react'
import * as d3 from 'd3'
import { motion } from 'framer-motion'
import type { AgentInfo, DeviceRecord } from '../types'
import { RISK_COLORS } from '../types'

interface Node extends d3.SimulationNodeDatum {
  id: string
  type: 'agent' | 'device'
  label: string
  risk?: string
  protocol?: string
  status?: string
  rssi?: number
}

interface Link extends d3.SimulationLinkDatum<Node> {
  source: string | Node
  target: string | Node
  strength: number
}

interface Props {
  agents: AgentInfo[]
  devices: DeviceRecord[]
  onNodeClick?: (id: string, type: 'agent' | 'device') => void
}

export default function ForceGraph({ agents, devices, onNodeClick }: Props) {
  const svgRef = useRef<SVGSVGElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const simRef = useRef<d3.Simulation<Node, Link> | null>(null)
  const [dims, setDims] = useState({ w: 800, h: 600 })
  const [, forceUpdate] = useState(0)

  const nodesRef = useRef<Node[]>([])
  const linksRef = useRef<Link[]>([])

  // Build graph data from agents + devices
  useEffect(() => {
    const agentNodes: Node[] = agents.map((a) => ({
      id: `agent-${a.agent_id}`,
      type: 'agent',
      label: a.name,
      status: a.status,
    }))

    const deviceNodes: Node[] = devices.map((d) => ({
      id: `device-${d.mac}`,
      type: 'device',
      label: d.name || d.mac,
      risk: d.risk_level,
      protocol: d.protocol,
      rssi: d.rssi,
    }))

    // Merge, preserving positions
    const prevById = new Map(nodesRef.current.map((n) => [n.id, n]))
    const allNodes: Node[] = [...agentNodes, ...deviceNodes].map((n) => {
      const prev = prevById.get(n.id)
      return prev ? { ...n, x: prev.x, y: prev.y, vx: prev.vx, vy: prev.vy } : n
    })

    // Links: each device connects to the closest (first) agent node
    const agentId = agentNodes[0]?.id
    const links: Link[] = agentId
      ? deviceNodes.map((d) => ({
          source: agentId,
          target: d.id,
          // RSSI -30 (close) → shorter link; -90 (far) → longer
          strength: Math.max(0.1, (d.rssi! + 100) / 100),
        }))
      : []

    // Agent-to-agent links
    for (let i = 0; i < agentNodes.length - 1; i++) {
      links.push({ source: agentNodes[i].id, target: agentNodes[i + 1].id, strength: 0.8 })
    }

    nodesRef.current = allNodes
    linksRef.current = links

    if (simRef.current) {
      simRef.current.nodes(allNodes)
      ;(simRef.current.force('link') as d3.ForceLink<Node, Link>).links(links)
      simRef.current.alpha(0.4).restart()
    }
  }, [agents, devices])

  // Observe container size
  useEffect(() => {
    if (!containerRef.current) return
    const ro = new ResizeObserver((entries) => {
      const { width, height } = entries[0].contentRect
      setDims({ w: width, h: height })
    })
    ro.observe(containerRef.current)
    return () => ro.disconnect()
  }, [])

  // Initialize D3 simulation
  useEffect(() => {
    const { w, h } = dims
    simRef.current = d3
      .forceSimulation<Node>(nodesRef.current)
      .force('link', d3.forceLink<Node, Link>(linksRef.current).id((d) => d.id).distance((l) => 80 + (1 - (l as Link).strength) * 120))
      .force('charge', d3.forceManyBody().strength(-200))
      .force('center', d3.forceCenter(w / 2, h / 2))
      .force('collision', d3.forceCollide(24))
      .on('tick', () => forceUpdate((n) => n + 1))

    return () => { simRef.current?.stop() }
  }, [dims])

  // Drag behavior
  const dragRef = useCallback((el: SVGCircleElement | null, node: Node) => {
    if (!el || !simRef.current) return
    const drag = d3.drag<SVGCircleElement, Node>()
      .on('start', (event) => {
        if (!event.active) simRef.current?.alphaTarget(0.3).restart()
        node.fx = node.x
        node.fy = node.y
      })
      .on('drag', (event) => {
        node.fx = event.x
        node.fy = event.y
      })
      .on('end', (event) => {
        if (!event.active) simRef.current?.alphaTarget(0)
        node.fx = null
        node.fy = null
      })
    d3.select(el).datum(node).call(drag)
  }, [])

  const nodes = nodesRef.current
  const links = linksRef.current

  return (
    <div ref={containerRef} className="relative w-full h-full">
      <svg ref={svgRef} width={dims.w} height={dims.h} style={{ display: 'block' }}>
        <defs>
          <filter id="glow-agent">
            <feGaussianBlur stdDeviation="4" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
          <filter id="glow-threat">
            <feGaussianBlur stdDeviation="6" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        </defs>

        {/* Links */}
        {links.map((link, i) => {
          const s = link.source as Node
          const t = link.target as Node
          if (!s.x || !t.x) return null
          return (
            <line
              key={i}
              x1={s.x} y1={s.y} x2={t.x} y2={t.y}
              stroke="rgba(0,255,157,0.2)"
              strokeWidth={1}
              strokeDasharray="4 4"
            />
          )
        })}

        {/* Nodes */}
        {nodes.map((node) => {
          if (!node.x || !node.y) return null
          const isAgent = node.type === 'agent'
          const color = isAgent
            ? (node.status === 'healthy' ? '#00ff9d' : '#f44336')
            : RISK_COLORS[(node.risk as keyof typeof RISK_COLORS) ?? 'UNKNOWN']

          return (
            <g
              key={node.id}
              transform={`translate(${node.x},${node.y})`}
              style={{ cursor: 'pointer' }}
              onClick={() => onNodeClick?.(node.id, node.type)}
            >
              {/* Glow ring for agents */}
              {isAgent && (
                <circle
                  r={18}
                  fill="none"
                  stroke={color}
                  strokeWidth={1}
                  opacity={0.3}
                  filter="url(#glow-agent)"
                />
              )}
              {/* Pulse ring for critical */}
              {node.risk === 'CRITICAL' && (
                <circle r={16} fill="none" stroke={color} strokeWidth={1.5} opacity={0.6}>
                  <animate attributeName="r" values="14;22;14" dur="2s" repeatCount="indefinite" />
                  <animate attributeName="opacity" values="0.6;0;0.6" dur="2s" repeatCount="indefinite" />
                </circle>
              )}

              <circle
                ref={(el) => el && dragRef(el as SVGCircleElement, node)}
                r={isAgent ? 14 : 9}
                fill={isAgent ? 'rgba(0,255,157,0.15)' : `${color}22`}
                stroke={color}
                strokeWidth={isAgent ? 2 : 1.5}
                filter={isAgent ? 'url(#glow-agent)' : undefined}
              />

              {/* Agent hexagon mark */}
              {isAgent && (
                <text
                  textAnchor="middle"
                  dominantBaseline="central"
                  fill={color}
                  style={{ userSelect: 'none', fontFamily: 'var(--font-mono)', fontWeight: 700, fontSize: '17px' }}
                >
                  ◈
                </text>
              )}

              {/* Label */}
              <text
                y={isAgent ? 28 : 22}
                textAnchor="middle"
                fill="rgba(232,245,240,0.85)"
                style={{ userSelect: 'none', fontFamily: 'var(--font-display)', fontSize: '16px', fontWeight: 600 }}
              >
                {node.label.length > 16 ? node.label.slice(0, 15) + '…' : node.label}
              </text>
            </g>
          )
        })}
      </svg>
    </div>
  )
}
