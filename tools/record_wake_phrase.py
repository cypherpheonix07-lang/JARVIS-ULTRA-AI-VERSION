# tools/record_wake_phrase.py
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import time
import os
from pathlib import Path

SAMPLE_RATE = 16000
DURATION = 2.0  # seconds
OUTPUT_DIR = Path("data/wake_templates")
OUTPUT_FILE = OUTPUT_DIR / "daddys_home.wav"

def record():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    print("=== JARVIS WAKE PHRASE RECORDER ===")
    print(f"Goal: Record yourself saying 'Daddy's home' clearly.")
    print("Wait for the 'START' prompt.")
    time.sleep(1)
    
    print("\n[3...]")
    time.sleep(1)
    print("[2...]")
    time.sleep(1)
    print("[1...]")
    time.sleep(1)
    
    print("\n🔴 START SPEAKING NOW!")
    rec = sd.rec(int(DURATION * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
    sd.wait()
    print("✅ RECORDING FINISHED.")
    
    write(str(OUTPUT_FILE), SAMPLE_RATE, rec)
    print(f"\nSUCCESS: Saved template to {OUTPUT_FILE}")
    print("You can now restart Jarvis to use the new template.")

if __name__ == "__main__":
    record()
