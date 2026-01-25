# simple wrapper calling whisper.cpp binary
import subprocess
from pathlib import Path

WHISPER_BIN = Path('./whisper.cpp/main')
WHISPER_MODEL = Path('./models/asr/ggml-base.en.bin')

class WhisperEngine:
    def transcribe(self, wav_path: str) -> str:
        if not WHISPER_BIN.exists() or not WHISPER_MODEL.exists():
            return ''
        cmd = [str(WHISPER_BIN), '-m', str(WHISPER_MODEL), '-f', wav_path, '--no-timestamps']
        out = subprocess.check_output(cmd)
        return out.decode('utf-8').strip().lower()
