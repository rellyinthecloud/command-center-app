export interface TestEvent {
    id?: string;
    agent: string;
    test_name: string;
    status: 'PASS' | 'FAIL' | 'WARN' | 'RUNNING';
    details: string;
}
