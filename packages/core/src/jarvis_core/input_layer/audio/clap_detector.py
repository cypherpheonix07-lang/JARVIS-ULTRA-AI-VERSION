import time
import threading
import numpy as np
import sounddevice as sd
from collections import deque
from jarvis_core.utils.audio.signal import bandpass_filter, rms
from jarvis_core.utils.config import config

CLAP_CONFIG = {
    "frame_size_ms": 30,
    "sample_rate": 16000,
    "bandpass_low": 500,
    "bandpass_high": 4000,
    "threshold_multiplier": 4.0,
    "min_peak_space_ms": 80,
    "double_clap_window_ms": 600,
    "cooldown_s": 1.5
}

class AdvancedClapDetector:
    def __init__(self, callback_on_wake):
        self.fs = CLAP_CONFIG["sample_rate"]
        self.frame_size = int((CLAP_CONFIG["frame_size_ms"]/1000.0) * self.fs)
        self.stream = None
        self.callback_on_wake = callback_on_wake

        self.low = CLAP_CONFIG["bandpass_low"]
        self.high = CLAP_CONFIG["bandpass_high"]
        self.threshold_mult = CLAP_CONFIG["threshold_multiplier"]
        self.min_peak_space = CLAP_CONFIG["min_peak_space_ms"]/1000.0
        self.double_window = CLAP_CONFIG["double_clap_window_ms"]/1000.0
        self.cooldown = CLAP_CONFIG["cooldown_s"]

        self.peak_times = deque()
        self.last_wake_ts = 0

        self.noise_window = deque(maxlen=100)
        self._stop = threading.Event()

    def _audio_callback(self, indata, frames, time_info, status):
        samples = indata[:, 0].astype(np.float32)
        filtered = bandpass_filter(samples, self.low, self.high, self.fs)
        energy = rms(filtered)

        self.noise_window.append(energy)
        baseline = float(np.median(self.noise_window)) if len(self.noise_window) > 5 else 1e-8
        threshold = baseline * self.threshold_mult

        now = time.time()
        if energy > threshold:
            if not self.peak_times or (now - self.peak_times[-1]) > self.min_peak_space:
                self.peak_times.append(now)
                while self.peak_times and (now - self.peak_times[0]) > self.double_window:
                    self.peak_times.popleft()
                if len(self.peak_times) >= 2:
                    if now - self.last_wake_ts > self.cooldown:
                        self.last_wake_ts = now
                        self.peak_times.clear()
                        try:
                            self.callback_on_wake()
                        except Exception as e:
                            print(f"[ERROR] Clap wake callback: {e}")

    def start(self):
        self._stop.clear()
        self.stream = sd.InputStream(callback=self._audio_callback,
                                     channels=1, samplerate=self.fs,
                                     blocksize=self.frame_size)
        self.stream.start()
        print("AdvancedClapDetector: active and listening")

    def stop(self):
        self._stop.set()
        if self.stream:
            self.stream.stop()
            self.stream.close()
