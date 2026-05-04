const { app, BrowserWindow, ipcMain } = require('electron');
const http = require('http');
const { spawn } = require('child_process');
const path = require('path');

const PORT = 8088;
let mainWindow;
let events = [];

const gotTheLock = app.requestSingleInstanceLock();

if (!gotTheLock) {
  app.quit();
} else {
  app.on('second-instance', () => {
    // Someone tried to run a second instance, focus our window
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.whenReady().then(() => {
    mainWindow = new BrowserWindow({
      width: 1400,
      height: 900,
      backgroundColor: '#0b0f19',
      title: 'WISMAS Test Canvas',
      webPreferences: {
        nodeIntegration: true,
        contextIsolation: false
      }
    });

    mainWindow.loadFile(path.join(__dirname, 'dist', 'index.html'));
    // mainWindow.webContents.openDevTools();

    // Create the HTTP server to receive events from python test scripts
    const server = http.createServer((req, res) => {
      res.setHeader('Access-Control-Allow-Origin', '*');
      
      if (req.method === 'POST' && req.url === '/api/log') {
        let body = '';
        req.on('data', chunk => body += chunk.toString());
        req.on('end', () => {
          try {
            const data = JSON.parse(body);
            // Handle updates
            let updated = false;
            if (data.id) {
              for (let i = 0; i < events.length; i++) {
                if (events[i].id === data.id) {
                  events[i] = data;
                  updated = true;
                  break;
                }
              }
            }
            if (!updated) events.push(data);
            
            // Send to UI
            mainWindow.webContents.send('test-event', data);
            
            res.writeHead(200);
            res.end('{"status":"ok"}');
          } catch(e) {
            res.writeHead(400);
            res.end('{"status":"error"}');
          }
        });
      } else if (req.url === '/api/events') {
        res.writeHead(200, {'Content-Type': 'application/json'});
        res.end(JSON.stringify(events));
      } else if (req.url === '/health') {
        res.writeHead(200, {'Content-Type': 'application/json'});
        res.end('{"status":"ok"}');
      } else {
        res.writeHead(404);
        res.end();
      }
    });

    server.listen(PORT, () => {
      console.log(`Electron Test Canvas Server running on port ${PORT}`);
    });
  });

  // Handle IPC from UI to run specific agent tests
  ipcMain.on('run-test-script', (event, testName) => {
    console.log(`Starting test: test_${testName}.py`);
    const scriptPath = path.join(__dirname, '..', `test_${testName}.py`);
    
    // We clear events on new manual run
    events = [];
    mainWindow.webContents.send('clear-events');

    const pythonProcess = spawn('uv', ['run', 'python', scriptPath], {
      cwd: path.join(__dirname, '..', '..', '..')
    });
    
    pythonProcess.stdout.on('data', (data) => console.log(`[PY] ${data}`));
    pythonProcess.stderr.on('data', (data) => console.error(`[PY ERR] ${data}`));
    
    pythonProcess.on('error', (err) => {
        console.error(`[PROCESS ERROR] Failed to start python process: ${err.message}`);
        mainWindow.webContents.send('test-event', {
            agent: testName,
            test_name: "Process Launcher",
            status: "FAIL",
            details: `Failed to launch test script: ${err.message}. Ensure 'uv' is installed and project is synced.`
        });
    });

    pythonProcess.on('close', (code) => {
        console.log(`[PROCESS] Test script exited with code ${code}`);
    });
  });

  ipcMain.on('clear-logs', () => {
    events = [];
  });

  ipcMain.on('audit-logic', (event, testName) => {
    console.log(`Starting blind audit for: ${testName}`);
    const scriptPath = path.join(__dirname, '..', 'audit_agent.py');
    
    const pythonProcess = spawn('uv', ['run', 'python', scriptPath, testName], {
      cwd: path.join(__dirname, '..', '..', '..')
    });
    
    pythonProcess.stdout.on('data', (data) => console.log(`[AUDIT] ${data}`));
    pythonProcess.stderr.on('data', (data) => console.error(`[AUDIT ERR] ${data}`));

    pythonProcess.on('error', (err) => {
        console.error(`[AUDIT ERROR] ${err.message}`);
    });
  });
}

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
