import { useQuery } from '@tanstack/react-query'

export interface ToolParam {
  name: string
  type: string
  ui_type: 'text' | 'number' | 'checkbox' | 'select' | 'interface_select' | 'mac_select' | 'protocol_select'
  required: boolean
  default: string | number | boolean | null
  options: string[]
}

export interface ToolSchema {
  name: string
  description: string
  full_doc: string
  parameters: ToolParam[]
  prompt_template: string
}

export interface AgentToolsResponse {
  agent_id: string
  tool_count: number
  tools: ToolSchema[]
}

const BASE = 'http://localhost:8002'

export function useAgentTools(agentId: string) {
  return useQuery<AgentToolsResponse>({
    queryKey: ['agent-tools', agentId],
    queryFn: () => fetch(`${BASE}/agents/${encodeURIComponent(agentId)}/tools`).then((r) => r.json() as Promise<AgentToolsResponse>),
    staleTime: 60_000,
    enabled: !!agentId,
  })
}
