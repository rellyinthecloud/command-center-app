import { useState, useEffect } from 'react'
import { useInterfaces, useDevices, useRunCommand } from '../../api/eventBridge'
import { useAppStore } from '../../store/useAppStore'
import { useAgentTools } from './types'
import ToolSelector from './ToolSelector'
import ToolDescription from './ToolDescription'
import ParamField from './ParamField'
import PromptPreview from './PromptPreview'
import ValidationError from './ValidationError'
import FormActions from './FormActions'
import AgentOfflineHint from './AgentOfflineHint'
import LoadingTools from './LoadingTools'
import NoToolsFound from './NoToolsFound'

export type { ToolParam, ToolSchema, AgentToolsResponse } from './types'
export { useAgentTools } from './types'

interface DynamicToolFormProps {
  agentId: string
  agentOnline: boolean
  onAddToChain?: (step: { agent_id: string; tool: string; params: Record<string, string>; prompt: string }) => void
  compact?: boolean
}

export default function DynamicToolForm({ agentId, agentOnline, onAddToChain }: DynamicToolFormProps) {
  const { data: toolData, isLoading } = useAgentTools(agentId)
  const { data: ifaceData } = useInterfaces()
  const { data: devices = [] } = useDevices()
  const { mutate: run, isPending } = useRunCommand()
  const { clearLiveOutput } = useAppStore()

  const [selectedTool, setSelectedTool] = useState('')
  const [paramValues, setParamValues] = useState<Record<string, string>>({})

  const tools = toolData?.tools ?? []
  const tool = tools.find((t) => t.name === selectedTool)

  useEffect(() => {
    if (!tool) return
    const defaults: Record<string, string> = {}
    for (const p of tool.parameters) {
      defaults[p.name] = p.default != null ? String(p.default) : ''
    }
    setParamValues(defaults)
  }, [selectedTool])

  useEffect(() => {
    if (tools.length > 0 && !selectedTool) setSelectedTool(tools[0].name)
  }, [tools])

  const interfaces = (ifaceData?.interfaces ?? []).filter((i) => i.wireless || i.name.startsWith('wl')).map((i) => i.name)
  const allInterfaces = (ifaceData?.interfaces ?? []).map((i) => i.name)
  const macs = devices.map((d) => d.mac)

  const buildPrompt = () => {
    if (!tool) return ''
    return [tool.name, ...tool.parameters.filter((p) => paramValues[p.name]).map((p) => `${p.name}=${paramValues[p.name]}`)].join(' ')
  }

  const validate = (): string | null => {
    if (!tool) return 'Select a tool'
    for (const p of tool.parameters) {
      if (p.required && !paramValues[p.name]) return `${p.name} is required`
    }
    return null
  }

  const handleExecute = () => {
    if (validate()) return
    clearLiveOutput()
    run({ agent_id: agentId, prompt: buildPrompt() })
  }

  const handleAddToChain = () => {
    if (!tool || !onAddToChain) return
    onAddToChain({ agent_id: agentId, tool: tool.name, params: { ...paramValues }, prompt: buildPrompt() })
  }

  const error = validate()
  const prompt = buildPrompt()

  if (isLoading) return <LoadingTools />
  if (tools.length === 0) return <NoToolsFound />

  return (
    <div className="flex flex-col gap-2.5 p-3">
      <div className="flex flex-col gap-1">
        <ToolSelector tools={tools} selected={selectedTool} onChange={setSelectedTool} />
        {tool?.description && <ToolDescription description={tool.description} />}
      </div>
      {tool && tool.parameters.length > 0 && (
        <div className="flex flex-col gap-2.5">
          {tool.parameters.map((param) => (
            <ParamField key={param.name} param={param} value={paramValues[param.name] ?? ''}
              onChange={(v) => setParamValues((prev) => ({ ...prev, [param.name]: v }))}
              interfaces={param.name === 'interface' ? (interfaces.length ? interfaces : allInterfaces) : allInterfaces}
              macs={macs} />
          ))}
        </div>
      )}
      <PromptPreview prompt={prompt} />
      <ValidationError error={error} show={!!selectedTool} />
      <FormActions isPending={isPending} agentOnline={agentOnline} hasError={!!error} hasTool={!!tool}
        onExecute={handleExecute} onAddToChain={handleAddToChain} showAddToChain={!!onAddToChain} />
      {!agentOnline && <AgentOfflineHint />}
    </div>
  )
}
