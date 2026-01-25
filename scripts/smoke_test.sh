#!/usr/bin/env bash
set -euo pipefail

# Smoke test for UltraJarvis pipeline
# Requires backend to be running (scripts/run_local.sh)

echo "--- UltraJarvis Smoke Test ---"

# Send a demo wake event
echo -e "\nSending demo wake event..."
curl -X POST http://127.0.0.1:8000/demo/event \
  -H "Content-Type: application/json" \
  -d '{"type":"wake","name":"jarvis","timestamp":'"$(date +%s)"',"confidence":0.88}'

echo -e "\nCheck the UI for event logs."
