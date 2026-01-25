const path = require('path');

// --- BOOTSTRAP: Handle ELECTRON_RUN_AS_NODE shadowing ---
// This handles cases where pnpm or wrappers force node mode on the Electron binary
if (process.env.ELECTRON_RUN_AS_NODE === '1') {
  console.log('--- UltraJarvis: Environment optimization active. ---');
  const { spawn } = require('child_process');
  const env = { ...process.env };
  delete env.ELECTRON_RUN_AS_NODE;
  const child = spawn(process.execPath, process.argv.slice(1), {
    env,
    stdio: 'inherit'
  });
  child.on('exit', (code) => process.exit(code || 0));
  return;
}
// --------------------------------------------------------

let electron;
try {
  electron = require('electron');
} catch (e) {}

// If shadowed by the npm 'electron' package which returns a string path
if (typeof electron === 'string' || !electron || !electron.app) {
  try {
    const originalPaths = module.paths;
    module.paths = []; // Force fallback to built-in Electron API
    electron = require('electron');
    module.paths = originalPaths;
  } catch (e) {}
}

const app = (electron && electron.app) ? electron.app : null;
const BrowserWindow = (electron && electron.BrowserWindow) ? electron.BrowserWindow : null;

if (!app) {
  console.error('CRITICAL: Electron API not found. Please ensure you are running with the Electron binary.');
  process.exit(1);
}

const isDev = !!process.env.VITE_DEV_SERVER_URL;
const devUrl = process.env.VITE_DEV_SERVER_URL || '';

function createWindow() {
  const win = new BrowserWindow({
    width: 1100,
    height: 720,
    backgroundColor: '#000000',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  });

  if (isDev && devUrl) {
    console.log('Loading Dev Server:', devUrl);
    const loadWithRetry = () => {
      win.loadURL(devUrl).catch((err) => {
        console.log(`Failed to connect to Vite dev server (${err.message}). Retrying in 1s...`);
        setTimeout(loadWithRetry, 1000);
      });
    };
    loadWithRetry();
    win.webContents.openDevTools();
  } else {
    // resolve index.html path (built renderer)
    const indexHtml = path.join(__dirname, '..', 'dist', 'renderer', 'index.html');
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
