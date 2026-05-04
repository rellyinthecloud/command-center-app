import { motion, AnimatePresence } from 'framer-motion'
import DynamicToolForm from '../DynamicToolForm'
import ChainBuilder from '../ChainBuilder'
import type { ChainStep } from '../ChainBuilder'
import type { RightPanel } from './constants'
import PanelTabs from './PanelTabs'

interface RightSidebarProps {
  rightPanel: RightPanel; chainSteps: ChainStep[]; chainCount: number; activeAgent: string; isOnline: boolean
  onChainStepsChange: (steps: ChainStep[]) => void
  onAddToChain: (step: { agent_id: string; tool: string; params: Record<string, string>; prompt: string }) => void
  onPanelChange: (p: RightPanel) => void
}

export default function RightSidebar({ rightPanel, chainSteps, chainCount, activeAgent, isOnline, onChainStepsChange, onAddToChain, onPanelChange }: RightSidebarProps) {
  return (
    <div className="flex flex-col border-l flex-shrink-0 overflow-hidden" style={{ width: '300px', borderColor: 'var(--border)' }}>
      <PanelTabs active={rightPanel} chainCount={chainCount} onChange={onPanelChange} />
      <div className="flex-1 overflow-hidden">
        <AnimatePresence mode="wait" initial={false}>
          {rightPanel === 'form' ? (
            <motion.div key="form" initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -10 }} transition={{ duration: 0.12 }} className="h-full overflow-y-auto">
              <DynamicToolForm agentId={activeAgent} agentOnline={isOnline} onAddToChain={onAddToChain} />
            </motion.div>
          ) : (
            <motion.div key="chain" initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -10 }} transition={{ duration: 0.12 }} className="h-full overflow-hidden">
              <ChainBuilder steps={chainSteps} onStepsChange={onChainStepsChange} />
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
