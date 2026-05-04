import { motion, AnimatePresence } from 'framer-motion'
import type { AgentRegistryEntry } from '../../types'
import AgentRow from './AgentRow'

export default function GroupBody({ open, agents }: { open: boolean; agents: AgentRegistryEntry[] }) {
  return (
    <AnimatePresence initial={false}>
      {open && (
        <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }}
          exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.2 }} className="overflow-hidden pl-2">
          {agents.map((agent) => <AgentRow key={agent.agent_id} agent={agent} />)}
        </motion.div>
      )}
    </AnimatePresence>
  )
}
