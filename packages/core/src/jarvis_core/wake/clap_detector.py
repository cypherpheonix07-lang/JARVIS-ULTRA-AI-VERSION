# optimized low-latency clap detector
import time
import numpy as np
import sounddevice as sd
import threading
from collections import deque

SAMPLE_RATE = 16000
FRAME_MS = 10
FRAME_SIZE = int(SAMPLE_RATE * FRAME_MS / 1000)
SHORT_TERM_S = 0.5
SHORT_TERM_FRAMES = int((SHORT_TERM_S * 1000) / FRAME_MS)
DEBOUNCE_MS = 120
DOUBLE_CLAP_MAX_MS = 600

class ClapDetector:
    def __init__(self, on_event_cb=None, device=None, sensitivity_multiplier=6.0):
        self.on_event_cb = on_event_cb
        self.device = device
        self._running = False
        self._last_clap_ts = 0
        self._pending_clap_ts = None
        self._ema_noise = 1e-6
        self._alpha = 0.2
        self.sensitivity_multiplier = sensitivity_multiplier

    def _rms(self, frame):
        return float(np.sqrt(np.mean(frame.astype(np.float64)**2) + 1e-12))

    def _emit(self, pattern, confidence=0.9):
        evt = {"type": "clap", "pattern": pattern, "timestamp": time.time(), "confidence": confidence}
        if self.on_event_cb:
            try:
                self.on_event_cb(evt)
            except Exception as e:
                print('clap callback error', e)

    def start_blocking(self):
        if self._running:
            return
        self._running = True
        try:
            with sd.InputStream(samplerate=SAMPLE_RATE, blocksize=FRAME_SIZE, channels=1, callback=self._callback, device=self.device):
                while self._running:
                    sd.sleep(100)
        except Exception as e:
            print('ClapDetector audio error:', e)
            self._running = False

    def stop(self):
        self._running = False

    def _callback(self, indata, frames, time_info, status):
        frame = indata[:, 0]
        rms = self._rms(frame)
        self._ema_noise = (1-self._alpha) * self._ema_noise + self._alpha * rms
        now = time.time()
        threshold = max(0.01, self._ema_noise * self.sensitivity_multiplier)
        if rms > threshold:
            # debounce
            if (now - self._last_clap_ts) * 1000 < DEBOUNCE_MS:
                return
            if self._pending_clap_ts and (now - self._pending_clap_ts) * 1000 <= DOUBLE_CLAP_MAX_MS:
                self._emit('double', confidence=min(1.0, 0.6 + rms*10))
                self._pending_clap_ts = None
                self._last_clap_ts = now
            else:
                self._pending_clap_ts = now
                def resolve(ts, rmsval):
                    time.sleep(DOUBLE_CLAP_MAX_MS/1000.0)
                    if self._pending_clap_ts == ts:
                        self._emit('single', confidence=min(1.0, 0.4 + rmsval*8))
                        self._pending_clap_ts = None
                        self._last_clap_ts = time.time()
                threading.Thread(target=resolve, args=(now, rms), daemon=True).start()
