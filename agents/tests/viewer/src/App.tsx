import React, { useState, useEffect } from 'react';
import { TestEvent } from './types';
import Sidebar from './components/Sidebar';
import Summary from './components/Summary';
import TestCard from './components/TestCard';
import LogicPane from './components/LogicPane';

// Safely require ipcRenderer for Electron environments
const ipcRenderer = (window as any).require ? (window as any).require('electron').ipcRenderer : null;

export default function App() {
    const [events, setEvents] = useState<TestEvent[]>([]);
    const [activeAgent, setActiveAgent] = useState<string | null>(null);

    useEffect(() => {
        if (!ipcRenderer) {
            console.warn("Not running in Electron context or nodeIntegration is false.");
            fetch('http://localhost:8088/api/events')
                .then(r => r.json())
                .then(data => setEvents(data))
                .catch(() => {});
            return;
        }

        const handleEvent = (_e: any, data: TestEvent) => {
            setEvents(prev => {
                const newEvents = [...prev];
                const id = data.id || `${data.agent}-${data.test_name}-${newEvents.length}`;
                const existingIdx = newEvents.findIndex(
                    evt => evt.id === id || (`${evt.agent}-${evt.test_name}-${newEvents.indexOf(evt)}` === id)
                );
                
                if (existingIdx >= 0) {
                    newEvents[existingIdx] = data;
                } else {
                    newEvents.unshift(data); // Prepend new events
                }
                return newEvents;
            });
        };

        const handleClear = () => setEvents([]);

        ipcRenderer.on('test-event', handleEvent);
        ipcRenderer.on('clear-events', handleClear);

        fetch('http://localhost:8088/api/events')
            .then(r => r.json())
            .then((data: TestEvent[]) => setEvents(data.reverse()))
            .catch(() => {});

        return () => {
            ipcRenderer.removeListener('test-event', handleEvent);
            ipcRenderer.removeListener('clear-events', handleClear);
        };
    }, []);

    const runTest = (agent: string) => {
        setActiveAgent(agent);
        if (ipcRenderer) ipcRenderer.send('run-test-script', agent);
    };
    
    const handleSelectAgent = (agent: string) => {
        setActiveAgent(agent);
    };

    const triggerAudit = () => {
        if (activeAgent && ipcRenderer) {
            ipcRenderer.send('audit-logic', activeAgent);
        }
    };

    const clearLogs = () => {
        if (ipcRenderer) ipcRenderer.send('clear-logs');
        setEvents([]);
    };

    return (
        <div style={{ display: 'flex', height: '100vh' }}>
            <Sidebar onRunTest={runTest} onSelect={handleSelectAgent} activeAgent={activeAgent} />
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', backgroundImage: 'radial-gradient(circle at 15% 50%, rgba(88, 166, 255, 0.03), transparent 25%)' }}>
                <header style={{ padding: '20px 30px', display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border-color)', background: 'rgba(11, 15, 25, 0.9)' }}>
                    <h2 style={{ margin: 0, fontSize: '1.3rem', display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <span style={{ width: 12, height: 12, background: 'var(--accent-blue)', borderRadius: '50%', boxShadow: '0 0 10px var(--accent-blue)' }} />
                        Test Canvas
                    </h2>
                    <div style={{ display: 'flex', gap: '10px' }}>
                        <button onClick={() => window.location.reload()} style={{ background: 'transparent', color: 'var(--accent-blue)', border: '1px solid var(--accent-blue)', padding: '6px 14px', borderRadius: '4px', cursor: 'pointer' }}>
                            Reload View
                        </button>
                        <button onClick={clearLogs} style={{ background: 'transparent', color: 'white', border: '1px solid var(--border-color)', padding: '6px 14px', borderRadius: '4px', cursor: 'pointer' }}>
                            Clear Output
                        </button>
                    </div>
                </header>
                
                <main style={{ flex: 1, padding: '30px', overflowY: 'auto' }}>
                    <LogicPane activeAgent={activeAgent} onAudit={triggerAudit} />
                    <Summary events={events} />
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: '20px' }}>
                        {events.map((evt, i) => (
                            <TestCard key={evt.id || i} event={evt} />
                        ))}
                    </div>
                </main>
            </div>
        </div>
    );
}
