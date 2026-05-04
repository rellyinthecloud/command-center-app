import http.server
import socketserver
import json
import logging
import sys

# Silence the default http.server logging
logging.getLogger().setLevel(logging.CRITICAL)

PORT = 8088
events = []

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WISMAS Universal Test Canvas</title>
    <style>
        :root {
            --bg-color: #0b0f19;
            --card-bg: rgba(22, 27, 34, 0.7);
            --border-color: rgba(48, 54, 61, 0.8);
            --text-main: #c9d1d9;
            --text-muted: #8b949e;
            --accent-blue: #58a6ff;
            --accent-green: #3fb950;
            --accent-red: #f85149;
            --accent-yellow: #d29922;
        }

        body { 
            background-color: var(--bg-color); 
            color: var(--text-main); 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            margin: 0;
            padding: 0;
            background-image: 
                radial-gradient(circle at 15% 50%, rgba(88, 166, 255, 0.04), transparent 25%),
                radial-gradient(circle at 85% 30%, rgba(63, 185, 80, 0.04), transparent 25%);
        }

        header {
            background: rgba(11, 15, 25, 0.9);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid var(--border-color);
            padding: 20px 40px;
            position: sticky;
            top: 0;
            z-index: 100;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        h1 {
            margin: 0;
            font-size: 1.5rem;
            font-weight: 600;
            letter-spacing: 1px;
            text-transform: uppercase;
            color: var(--text-main);
            display: flex;
            align-items: center;
            gap: 10px;
        }

        h1::before {
            content: '';
            display: inline-block;
            width: 12px;
            height: 12px;
            background-color: var(--accent-blue);
            border-radius: 50%;
            box-shadow: 0 0 10px var(--accent-blue);
        }

        .actions button {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-color);
            color: var(--text-main);
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            transition: all 0.2s;
        }

        .actions button:hover {
            background: rgba(255, 255, 255, 0.1);
            border-color: var(--text-muted);
        }

        .container {
            max-width: 1200px;
            margin: 40px auto;
            padding: 0 20px;
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
        }

        .card { 
            background: var(--card-bg);
            backdrop-filter: blur(16px);
            border: 1px solid var(--border-color); 
            border-radius: 8px; 
            padding: 20px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.2);
            transition: transform 0.2s, box-shadow 0.2s;
            animation: slideIn 0.4s ease-out forwards;
            opacity: 0;
            transform: translateY(10px);
        }

        @keyframes slideIn {
            to { opacity: 1; transform: translateY(0); }
        }

        .card:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 25px rgba(0,0,0,0.3);
        }

        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            border-bottom: 1px solid rgba(255,255,255,0.05);
            padding-bottom: 10px;
        }

        .agent-badge {
            background: rgba(88, 166, 255, 0.1);
            color: var(--accent-blue);
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .test-name { 
            font-weight: 600; 
            font-size: 1.1rem;
            color: white;
        }

        .status {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            font-weight: bold;
            font-size: 0.9rem;
        }

        .status::before {
            content: '';
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
        }

        .status.PASS { color: var(--accent-green); }
        .status.PASS::before { background-color: var(--accent-green); box-shadow: 0 0 8px var(--accent-green); }
        
        .status.FAIL { color: var(--accent-red); }
        .status.FAIL::before { background-color: var(--accent-red); box-shadow: 0 0 8px var(--accent-red); }
        
        .status.WARN { color: var(--accent-yellow); }
        .status.WARN::before { background-color: var(--accent-yellow); box-shadow: 0 0 8px var(--accent-yellow); }

        .status.RUNNING { color: var(--accent-blue); }
        .status.RUNNING::before { background-color: var(--accent-blue); box-shadow: 0 0 8px var(--accent-blue); animation: pulse 1s infinite; }

        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.4; }
            100% { opacity: 1; }
        }

        .details {
            margin-top: 15px;
            color: var(--text-muted);
            font-family: monospace;
            font-size: 0.9rem;
            background: rgba(0,0,0,0.3);
            padding: 10px;
            border-radius: 4px;
            white-space: pre-wrap;
            word-break: break-all;
            max-height: 150px;
            overflow-y: auto;
        }

        .details::-webkit-scrollbar { width: 6px; }
        .details::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 3px; }

        .summary-bar {
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            padding: 15px 20px;
            border-radius: 8px;
            margin-bottom: 30px;
            display: flex;
            gap: 30px;
            font-weight: 600;
        }

        .summary-item { display: flex; align-items: center; gap: 10px; }
        .summary-value { font-size: 1.2rem; }
    </style>
</head>
<body>
    <header>
        <h1>WISMAS Test Canvas</h1>
        <div class="actions">
            <button onclick="clearLogs()">Clear Output</button>
        </div>
    </header>

    <div class="container">
        <div class="summary-bar" id="summary">
            <div class="summary-item">Total Tests: <span class="summary-value" id="tot">0</span></div>
            <div class="summary-item" style="color: var(--accent-green)">Passed: <span class="summary-value" id="pas">0</span></div>
            <div class="summary-item" style="color: var(--accent-red)">Failed: <span class="summary-value" id="fai">0</span></div>
        </div>
        <div class="grid" id="log">
            <!-- Cards go here -->
        </div>
    </div>

    <script>
        let renderedIds = new Set();

        function clearLogs() {
            fetch('/api/clear', { method: 'POST' }).then(() => {
                document.getElementById('log').innerHTML = '';
                renderedIds.clear();
                updateSummary(0,0,0);
            });
        }

        function updateSummary(tot, pas, fai) {
            document.getElementById('tot').innerText = tot;
            document.getElementById('pas').innerText = pas;
            document.getElementById('fai').innerText = fai;
        }

        setInterval(() => {
            fetch('/api/events')
                .then(r => r.json())
                .then(data => {
                    const log = document.getElementById('log');
                    let pas = 0, fai = 0;

                    // Simple reconciliation (in production we'd use proper state binding)
                    data.forEach((e, idx) => {
                        const id = e.id || `${e.agent}-${e.test_name}-${idx}`;
                        
                        if (e.status === 'PASS') pas++;
                        if (e.status === 'FAIL') fai++;

                        if (!renderedIds.has(id)) {
                            renderedIds.add(id);
                            const card = document.createElement('div');
                            card.className = 'card';
                            card.id = id;
                            card.innerHTML = `
                                <div class="card-header">
                                    <span class="agent-badge">${e.agent}</span>
                                    <div class="status ${e.status}">${e.status}</div>
                                </div>
                                <div class="test-name">${e.test_name}</div>
                                <div class="details">${e.details}</div>
                            `;
                            // Prepend so newest is on top
                            log.insertBefore(card, log.firstChild);
                        } else {
                            // Update existing (e.g. RUNNING -> PASS)
                            const card = document.getElementById(id);
                            if (card) {
                                card.querySelector('.status').className = `status ${e.status}`;
                                card.querySelector('.status').innerText = e.status;
                                card.querySelector('.details').innerText = e.details;
                            }
                        }
                    });
                    
                    updateSummary(data.length, pas, fai);
                });
        }, 1000);
    </script>
</body>
</html>
"""

class TestViewerHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass # Suppress standard HTTP logs

    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode('utf-8'))
        elif self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')
        elif self.path == '/api/events':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(events).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == '/api/log':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # If an event with the same ID is already in the list, replace it (for updating RUNNING to PASS/FAIL)
            event_id = data.get('id')
            updated = False
            if event_id:
                for i, evt in enumerate(events):
                    if evt.get('id') == event_id:
                        events[i] = data
                        updated = True
                        break
            
            if not updated:
                events.append(data)
                
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')
        elif self.path == '/api/clear':
            events.clear()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')
        else:
            self.send_response(404)
            self.end_headers()

def run():
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), TestViewerHandler) as httpd:
        print(f"[*] WISMAS Test Canvas running on http://localhost:{PORT}")
        httpd.serve_forever()

if __name__ == '__main__':
    run()
