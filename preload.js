const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electron', {
    send: (channel, data) => {
        let validChannels = ['window-minimize', 'window-maximize', 'window-close', 'mission-start', 'mission-stop', 'mission-reset'];
        if (validChannels.includes(channel)) {
            ipcRenderer.send(channel, data);
        }
    }
});
