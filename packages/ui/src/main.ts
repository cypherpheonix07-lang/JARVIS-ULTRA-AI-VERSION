import { app, BrowserWindow } from 'electron';
import path from 'path';
import { fileURLToPath } from 'url';

const isDev = !!process.env.VITE_DEV_SERVER_URL;
const devUrl = process.env.VITE_DEV_SERVER_URL || '';

function createWindow() {
  const win = new BrowserWindow({
    width: 1100,
    height: 720,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
    }
  });

  if (isDev && devUrl) {
    win.loadURL(devUrl);
    win.webContents.openDevTools();
  } else {
    // resolve index.html path (built renderer)
    const indexHtml = path.join(__dirname, '..', 'renderer', 'index.html');
    win.loadFile(indexHtml);
  }
}

app.whenReady().then(() => {
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
