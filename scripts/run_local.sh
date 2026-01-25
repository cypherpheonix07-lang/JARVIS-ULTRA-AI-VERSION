#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

source .venv/bin/activate || true
export PYTHONPATH="$ROOT_DIR/packages/core/src"
export LANG=C.UTF-8
export PYTHONIOENCODING=utf8

LOGDIR="$ROOT_DIR/data/logs"
mkdir -p "$LOGDIR"

# Start backend (FastAPI) in background with logging
echo "Starting backend (FastAPI demo) on http://127.0.0.1:8000"
uvicorn jarvis_core.server:app --reload --host 127.0.0.1 --port 8000 > "$LOGDIR/uvicorn.log" 2>&1 &
BACKEND_PID=$!

# Wait briefly for backend
sleep 1

# Launch Electron UI
echo "Launching Electron UI..."
cd packages/ui
pnpm run dev > "$LOGDIR/ui.log" 2>&1 &
UI_PID=$!
cd - >/dev/null

echo "Processes started: Backend ($BACKEND_PID), UI ($UI_PID)"
# simple trap to kill children on exit
trap "echo 'Stopping...'; kill $BACKEND_PID $UI_PID 2>/dev/null || true; wait $BACKEND_PID $UI_PID 2>/dev/null || true; exit" SIGINT SIGTERM

wait
