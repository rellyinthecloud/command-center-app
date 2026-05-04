import React from 'react';
import { TestEvent } from '../types';

export default function Summary({ events }: { events: TestEvent[] }) {
    const passed = events.filter(e => e.status === 'PASS').length;
    const failed = events.filter(e => e.status === 'FAIL').length;
    
    return (
        <div style={{
            background: 'var(--card-bg)',
            border: '1px solid var(--border-color)',
            padding: '15px 20px',
            borderRadius: 8,
            marginBottom: 20,
            display: 'flex',
            gap: 30,
            fontWeight: 600
        }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                Total Tests: <span style={{ fontSize: '1.2rem' }}>{events.length}</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, color: 'var(--accent-green)' }}>
                Passed: <span style={{ fontSize: '1.2rem' }}>{passed}</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, color: 'var(--accent-red)' }}>
                Failed: <span style={{ fontSize: '1.2rem' }}>{failed}</span>
            </div>
        </div>
    );
}
