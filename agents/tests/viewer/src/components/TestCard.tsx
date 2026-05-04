import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { TestEvent } from '../types';

export default function TestCard({ event }: { event: TestEvent }) {
    const getStatusColor = (status: string) => {
        if (status === 'PASS') return 'var(--accent-green)';
        if (status === 'FAIL') return 'var(--accent-red)';
        if (status === 'WARN') return 'var(--accent-yellow)';
        return 'var(--accent-blue)';
    };

    const statusColor = getStatusColor(event.status);

    return (
        <div style={{
            background: 'var(--card-bg)',
            border: '1px solid var(--border-color)',
            borderRadius: 8,
            padding: 20,
            animation: 'slideIn 0.3s ease-out'
        }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
                <span style={{
                    background: 'rgba(88, 166, 255, 0.1)',
                    color: 'var(--accent-blue)',
                    padding: '4px 8px',
                    borderRadius: 12,
                    fontSize: '0.8rem'
                }}>
                    {event.agent}
                </span>
                <div style={{ fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: 6, color: statusColor }}>
                    <span style={{
                        width: 8,
                        height: 8,
                        borderRadius: '50%',
                        background: statusColor,
                        boxShadow: `0 0 8px ${statusColor}`,
                        animation: event.status === 'RUNNING' ? 'pulse 1s infinite' : 'none'
                    }} />
                    {event.status}
                </div>
            </div>
            <div style={{ fontWeight: 'bold', fontSize: '1.1rem', color: 'white', marginBottom: 10 }}>
                {event.test_name}
            </div>
            <div style={{
                marginTop: 10,
                color: 'var(--text-main)',
                background: '#000',
                padding: '10px 15px',
                borderRadius: 4,
                fontSize: '0.9rem',
                maxHeight: 250,
                overflowY: 'auto',
                lineHeight: 1.5,
                borderLeft: `4px solid ${statusColor}`
            }}>
                <ReactMarkdown 
                    remarkPlugins={[remarkGfm]}
                    components={{
                        p: ({node, ...props}) => <p style={{margin: '8px 0', fontSize: '0.95rem'}} {...props} />,
                        ul: ({node, ...props}) => <ul style={{margin: '5px 0', paddingLeft: 20}} {...props} />,
                        li: ({node, ...props}) => <li style={{margin: '2px 0'}} {...props} />,
                        pre: ({node, ...props}) => (
                            <pre style={{
                                background: '#0d1117', 
                                padding: '12px', 
                                borderRadius: '6px', 
                                overflowX: 'auto', 
                                margin: '10px 0',
                                border: '1px solid #30363d',
                                boxShadow: 'inset 0 0 10px rgba(0,0,0,0.5)'
                            }} {...props} />
                        ),
                        code: ({node, ...props}) => (
                            <code style={{
                                fontFamily: '"Fira Code", "JetBrains Mono", monospace',
                                fontSize: '0.85rem',
                                color: '#79c0ff'
                            }} {...props} />
                        )
                    }}
                >
                    {event.details}
                </ReactMarkdown>
            </div>
        </div>
    );
}
