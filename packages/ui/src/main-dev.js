// quick dev-electron bootstrap: load compiled ts-node main or simple main that reads env
const path = require('path');
const { spawn } = require('child_process');

const fs = require('fs');

const tsNodeMain = path.join(__dirname, 'main.ts');
console.log('--- Electron Dev Loader ---');
console.log('Target:', tsNodeMain);

try {
  // Try to use ts-node from node_modules relative to this file
  const tsNodePath = path.resolve(__dirname, '../node_modules/ts-node');
  if (fs.existsSync(tsNodePath)) {
      console.log('Using local ts-node...');
      require(tsNodePath).register({
        transpileOnly: true,
        compilerOptions: { module: "commonjs", target: "esnext" }
      });
  } else {
      console.log('Local ts-node not found, trying global/standard require...');
      require('ts-node').register({ transpileOnly: true });
  }
  require(tsNodeMain);
} catch (e) {
  console.error('Failed to load ts-node or main.ts:', e.message);
  const distMain = path.join(__dirname, '..', 'dist', 'main.js');
  if (fs.existsSync(distMain)) {
    console.log('Falling back to dist/main.js...');
    require(distMain);
  } else {
    console.error('CRITICAL: Cannot start electron. Please run "pnpm run build" or "pnpm install".');
    process.exit(1);
  }
}
