import sounddevice as sd
import numpy as np
import time

SR = 16000
DUR = 3.0

def record(seconds=3):
    print('Recording...')
    rec = sd.rec(int(seconds*SR), samplerate=SR, channels=1, dtype='float32')
    sd.wait()
    return rec[:,0]

print('Step 1: stay silent for 3s to establish noise floor')
_ = record(3)
print('Now perform 5 sample claps with a 1s gap each; press Enter to start')
input()
claps = []
for i in range(5):
    print(f'Get ready for clap {i+1}...')
    time.sleep(0.6)
    s = record(0.6)
    r = float(np.sqrt(np.mean(s**2)+1e-12))
    print(f'Detected RMS: {r:.6f}')
    claps.append(r)
    time.sleep(0.3)

mean_rms = np.mean(claps)
print(f'\n--- Calibration Complete ---')
print(f'Mean clap RMS: {mean_rms:.6f}')
print(f'Recommended sensitivity_multiplier: {6.0 / (mean_rms * 100) if mean_rms > 0 else 6.0}')
print('Adjust this in packages/core/src/jarvis_core/wake/clap_detector.py if needed.')
