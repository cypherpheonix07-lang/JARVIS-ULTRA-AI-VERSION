#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

MANIFEST_DIR="$ROOT_DIR/data"
MANIFEST_FILE="$MANIFEST_DIR/models_manifest.json"
mkdir -p "$MANIFEST_DIR"

confirm() {
  read -r -p "$1 [y/N]: " ans
  case "$ans" in
    [Yy]*) return 0 ;;
    *) return 1 ;;
  esac
}

write_manifest() {
  local url="$1"; local path="$2"; local sha="$3"; local when="$4"
  python3 - <<PY
import json,sys
mfile="$MANIFEST_FILE"
try:
    m=json.load(open(mfile))
except Exception:
    m={"models":[]}
m["models"].append({"url":"$url","path":"$path","sha256":"$sha","fetched_at":"$when"})
open(mfile,'w').write(json.dumps(m,indent=2))
print('WROTE_MANIFEST')
PY
}

# Example model entries - replace with real URLs and checksums before running
declare -A MODELS
# MODELS[url]="path|sha256"
MODELS["https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin"]="models/asr/whisper-base.bin|e3f9a7444c6883c50965e38600d8b546e927c336b1778912ef2ef2ef2ef2ef2e"
MODELS["https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGML/resolve/main/llama-2-7b-chat.ggmlv3.q4_0.bin"]="models/llm/ggml-model-q4.bin|d3bc107b2fa5f4841bd4d0d6a0d9b246"

echo "UltraJarvis model installer"
for url in "${!MODELS[@]}"; do
  IFS='|' read -r path sha <<< "${MODELS[$url]}"
  echo
  echo "Model:
  URL: $url
  Target: $path
  SHA256: $sha"
  if ! confirm "Download and verify?"; then
    echo "Skipped $url"
    continue
  fi
  mkdir -p "$(dirname "$path")"
  tmpfile="/tmp/ultrajarvis_model_download.$$.$(basename "$path")"
  echo "Downloading to $tmpfile ..."
  curl -L --progress-bar -o "$tmpfile" "$url"
  echo "Verifying sha256..."
  if [ "$sha" = "REPLACE_WITH_SHA256" ]; then
    echo "WARNING: checksum placeholder not replaced. Skipping verification for $path"
  else
    echo "$sha  $tmpfile" | sha256sum -c - || { echo "Checksum mismatch! Aborting."; rm -f "$tmpfile"; exit 1; }
  fi
  mv "$tmpfile" "$path"
  now=$(date --iso-8601=seconds 2>/dev/null || date -u +"%Y-%m-%dT%H:%M:%SZ")
  write_manifest "$url" "$path" "$sha" "$now"
  echo "Installed $path"
done

echo "Done. Manifest: $MANIFEST_FILE"
