import React, { useState } from 'react';

const AGENTS = [
    { id: 'orchestrator', name: '🚀 Orchestrator' },
    { id: 'discovery', name: '📡 Discovery Agent' },
    { id: 'tooling', name: '🛠️ Tooling Agent' },
    { id: 'environment_manager', name: '📦 Env Manager' },
    { id: 'offensive_scan_detector', name: '🛡️ Scan Detector' }
];

export default function Sidebar({ onRunTest, onSelect, activeAgent }: { onRunTest: (id: string) => void, onSelect: (id: string) => void, activeAgent: string | null }) {

    const handleRun = (id: string) => {
        onRunTest(id);
    };

    const handleSelect = (id: string) => {
        onSelect(id);
    };

    return (
        <div style={{ width: 260, background: 'var(--sidebar-bg)', borderRight: '1px solid var(--border-color)', display: 'flex', flexDirection: 'column' }}>
            <div style={{ padding: 20, fontSize: '1.2rem', fontWeight: 'bold', borderBottom: '1px solid var(--border-color)', color: 'white', display: 'flex', alignItems: 'center', gap: 10 }}>
                <span style={{ width: 10, height: 10, background: 'var(--accent-blue)', borderRadius: '50%', boxShadow: '0 0 10px var(--accent-blue)' }} />
                WISMAS Test Runner
            </div>
            <div style={{ padding: 15, flex: 1, overflowY: 'auto' }}>
                {AGENTS.map(agent => (
                    <div key={agent.id} style={{ marginBottom: 5, display: 'flex', gap: 5 }}>
                        <button
                            onClick={() => handleSelect(agent.id)}
                            style={{
                                flex: 1,
                                background: activeAgent === agent.id ? 'rgba(88, 166, 255, 0.1)' : 'transparent',
                                borderColor: activeAgent === agent.id ? 'var(--accent-blue)' : 'transparent',
                                color: activeAgent === agent.id ? 'var(--accent-blue)' : 'var(--text-main)',
                                borderWidth: 1,
                                borderStyle: 'solid',
                                padding: '10px 15px',
                                textAlign: 'left',
                                borderRadius: 6,
                                cursor: 'pointer',
                                fontSize: '0.95rem',
                                transition: 'all 0.2s'
                            }}
                            onMouseEnter={(e) => { if (activeAgent !== agent.id) e.currentTarget.style.background = 'rgba(255,255,255,0.05)'; }}
                            onMouseLeave={(e) => { if (activeAgent !== agent.id) e.currentTarget.style.background = 'transparent'; }}
                        >
                            {agent.name}
                        </button>
                        <button 
                            onClick={() => handleRun(agent.id)}
                            style={{
                                background: 'transparent',
                                border: '1px solid var(--border-color)',
                                color: 'var(--text-main)',
                                borderRadius: 6,
                                padding: '0 10px',
                                cursor: 'pointer'
                            }}
                            title="Run Test Suite"
                            onMouseEnter={(e) => { e.currentTarget.style.background = 'rgba(63, 185, 80, 0.2)'; e.currentTarget.style.color = 'var(--accent-green)'; }}
                            onMouseLeave={(e) => { e.currentTarget.style.background = 'transparent'; e.currentTarget.style.color = 'var(--text-main)'; }}
                        >
                            ▶
                        </button>
                    </div>
                ))}
            </div>
        </div>
    );
}
