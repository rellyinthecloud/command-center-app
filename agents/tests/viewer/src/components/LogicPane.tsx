import React from 'react';
import agentLogic from '../agent_logic.json';

export default function LogicPane({ activeAgent, onAudit }: { activeAgent: string | null, onAudit: () => void }) {
    if (!activeAgent) return null;

    const logic = (agentLogic as any)[activeAgent] || (agentLogic as any)[activeAgent.replace('_agent', '')];

    if (!logic) {
        return (
            <div style={{ background: 'var(--card-bg)', border: '1px solid var(--border-color)', borderRadius: 8, padding: 20, marginBottom: 20 }}>
                <p>No professed logic found for this agent in agent_logic.json</p>
            </div>
        );
    }

    return (
        <div style={{
            background: 'var(--card-bg)',
            border: '1px solid var(--border-color)',
            borderRadius: 8,
            padding: 20,
            marginBottom: 20,
            animation: 'slideIn 0.3s ease-out',
            display: 'flex',
            flexDirection: 'column',
            gap: 10
        }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <h3 style={{ margin: '0 0 5px 0', color: 'var(--accent-blue)' }}>Professed Logic & Architecture</h3>
                    <div style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>Role: {logic.role}</div>
                </div>
                <button 
                    onClick={onAudit}
                    style={{
                        background: 'rgba(88, 166, 255, 0.1)',
                        border: '1px solid var(--accent-blue)',
                        color: 'var(--accent-blue)',
                        padding: '8px 16px',
                        borderRadius: 4,
                        cursor: 'pointer',
                        fontWeight: 'bold',
                        display: 'flex',
                        alignItems: 'center',
                        gap: 8,
                        transition: 'all 0.2s'
                    }}
                    onMouseEnter={e => { e.currentTarget.style.background = 'var(--accent-blue)'; e.currentTarget.style.color = '#fff'; }}
                    onMouseLeave={e => { e.currentTarget.style.background = 'rgba(88, 166, 255, 0.1)'; e.currentTarget.style.color = 'var(--accent-blue)'; }}
                >
                    <span style={{ fontSize: '1.2rem' }}>🔍</span> Audit Logic (Qwen)
                </button>
            </div>
            
            <p style={{ margin: '10px 0', fontSize: '0.95rem', lineHeight: 1.5 }}>
                {logic.description}
            </p>
            
            <div>
                <strong style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>Intended Tools:</strong>
                <ul style={{ margin: '5px 0 0 0', paddingLeft: 20, fontSize: '0.9rem' }}>
                    {logic.tools.map((t: string, i: number) => <li key={i}>{t}</li>)}
                </ul>
            </div>
        </div>
    );
}
