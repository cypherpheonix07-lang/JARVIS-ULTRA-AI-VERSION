#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

echo "== Ultra-Jarvis Bootstrap =="
PYTHON=${PYTHON:-python3}
NODE=${NODE:-node}
PNPM=${PNPM:-pnpm}

# Create Python venv
if [ ! -d ".venv" ]; then
  echo "Creating virtualenv..."
  $PYTHON -m venv .venv
fi
source .venv/bin/activate

pip install --upgrade pip
echo "Installing Python requirements..."
pip install -r packages/core/requirements.txt || true

# Node: install dependencies for UI
if ! command -v $PNPM >/dev/null 2>&1; then
  echo "pnpm not found. Installing pnpm temporarily..."
  npm install -g pnpm
fi
cd packages/ui
$PNPM install --silent
cd - >/dev/null

# Prepare models dir placeholders
mkdir -p models/asr models/tts models/llm
cat > models/README.md <<'MD'
# Models directory
Place recommended models here. Example downloads:

# Whisper small (example):
# wget -O models/asr/whisper-small.bin <URL-TO-MODEL>

# Local LLM ggml (example):
# wget -O models/llm/ggml-model-q4.bin <URL-TO-LLM>

MD

echo "Bootstrap complete. Activate venv: source .venv/bin/activate"

# quick RAM check (Linux-like environments)
if [ -f /proc/meminfo ]; then
  RAM_KB=$(awk '/MemTotal/ {print $2}' /proc/meminfo)
  RAM_GB=$((RAM_KB/1024/1024))
  if [ "$RAM_GB" -lt 8 ]; then
    echo "WARNING: System has ${RAM_GB}GB RAM. Consider using smaller models or remote LLMs." >&2
  fi
fi
