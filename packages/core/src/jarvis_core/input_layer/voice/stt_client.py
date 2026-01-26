import os
import wave
import sounddevice as sd
import numpy as np
from tempfile import NamedTemporaryFile
from jarvis_core.asr.whisper_engine import WhisperEngine

class VoiceInputClient:
    def __init__(self):
        # We reuse our high-fidelity local whisper engine
        self.whisper = WhisperEngine()

    def record_and_transcribe(self, seconds: int = 6) -> str:
        """
        Records audio and transcribes it using the local Whisper engine.
        """
        print(f"[INFO] Recording for {seconds} seconds...")
        fs = 16000
        data = sd.rec(int(seconds * fs), samplerate=fs, channels=1, dtype='int16')
        sd.wait()
        
        # Write to temporary WAV for whisper compatibility if needed, 
        # though our WhisperEngine likely takes file paths.
        with NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            with wave.open(tmp.name, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(fs)
                wf.writeframes(data.tobytes())
            
            out_path = tmp.name
        
        try:
            text = self.whisper.transcribe(out_path)
            return text
        finally:
            if os.path.exists(out_path):
                os.remove(out_path)
