"""
keyword_spotter.py
Lightweight template-based keyword spotter using MFCC + DTW.

Features:
 - CLI utility to record a template phrase (e.g., "jarvis").
 - Runs in streaming mode and matches incoming audio frames by computing MFCC and DTW distance.
 - Emits on_wake callbacks with confidence score.

Dependencies:
  pip install sounddevice soundfile numpy python_speech_features

Usage:
  # record a template (speak wakeword multiple times)
  python keyword_spotter.py --record-template jarvis --out templates/jarvis.npz

  # run in live mode
  python keyword_spotter.py --template templates/jarvis.npz
"""

import os
import time
import asyncio
import numpy as np
from dataclasses import dataclass, asdict
from typing import Callable, Optional, List
from pathlib import Path

try:
    import sounddevice as sd
    import soundfile as sf
except Exception:
    sd = None
    sf = None

from jarvis_core.utils.config import config

# MFCC extraction
try:
    from python_speech_features import mfcc
except Exception:
    mfcc = None

# ---- Configurable params ----
SAMPLE_RATE = config.get("audio.sample_rate", 16000)
WAKEWORD_THRESHOLD = config.get("wake.wakeword_threshold", 0.60)
FRAME_MS = config.get("audio.frame_ms", 1000) # For keyword spotter
def dtw_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Compute DTW distance between two 2D arrays (time x features)."""
    n, m = a.shape[0], b.shape[0]
    D = np.full((n + 1, m + 1), np.inf, dtype=np.float64)
    D[0, 0] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = np.linalg.norm(a[i - 1] - b[j - 1])
            D[i, j] = cost + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
    return float(D[n, m])

@dataclass
class WakeEvent:
    name: str
    timestamp: float
    confidence: float

class TemplateWakeword:
    def __init__(self, name: str, mfcc_templates: List[np.ndarray]):
        self.name = name
        self.templates = mfcc_templates  # list of MFCC matrices

    @classmethod
    def load(cls, path: str):
        data = np.load(path, allow_pickle=True)
        name = str(data["name"].tolist())
        templates = [data[f"t{i}"] for i in range(len(data.files) - 1)]
        return cls(name=name, mfcc_templates=templates)

    def save(self, path: str):
        arr = {"name": np.array(self.name)}
        for i, t in enumerate(self.templates):
            arr[f"t{i}"] = t
        np.savez_compressed(path, **arr)

class KeywordSpotter:
    def __init__(self, template: TemplateWakeword, on_wake: Optional[Callable[[WakeEvent], None]] = None,
                 sample_rate: int = 16000, frame_ms: int = 1000):
        """
        frame_ms: how long chunk (ms) to use for matching (templates must be similar length)
        """
        if mfcc is None:
            raise RuntimeError("python_speech_features is required. pip install python_speech_features")
        if sd is None:
            raise RuntimeError("sounddevice is required. pip install sounddevice")
        self.template = template
        self.on_wake = on_wake
        self.sample_rate = sample_rate
        self.frame_ms = frame_ms
        self.frame_size = int(sample_rate * frame_ms / 1000)
        self._running = False
        self._loop = None

    async def start(self, device: Optional[int | str] = None):
        self._loop = asyncio.get_running_loop()
        self._running = True

        def callback(indata, frames, time_info, status):
            if status:
                pass
            mono = np.copy(indata[:, 0])
            try:
                self._loop.call_soon_threadsafe(self._on_audio_chunk, mono)
            except Exception:
                pass

        stream = sd.InputStream(samplerate=self.sample_rate, blocksize=self.frame_size,
                                device=device, channels=1, callback=callback)
        stream.start()
        try:
            while self._running:
                await asyncio.sleep(0.5)
        finally:
            stream.stop()
            stream.close()

    def stop(self):
        self._running = False

    def _on_audio_chunk(self, chunk: np.ndarray):
        # compute mfcc for chunk
        mf = mfcc(chunk, samplerate=self.sample_rate, winlen=0.025, winstep=0.01, numcep=13)
        # compare to each template using DTW distance
        best_score = float("inf")
        for tmpl in self.template.templates:
            try:
                d = dtw_distance(mf, tmpl)
            except Exception:
                d = float("inf")
            if d < best_score:
                best_score = d
        # convert distance to confidence (ad-hoc)
        # lower dtw distance -> higher confidence. We normalize by length and a heuristic factor.
        conf = np.exp(-best_score / (mf.shape[0] + 1e-8) / 20.0)
        # thresholding — user can tune
        if conf > 0.6:
            evt = WakeEvent(name=self.template.name, timestamp=time.time(), confidence=float(conf))
            # dispatch callback in background
            if asyncio.iscoroutinefunction(self.on_wake):
                asyncio.create_task(self.on_wake(evt))
            else:
                # call sync cb in thread
                loop = asyncio.get_event_loop()
                loop.run_in_executor(None, lambda: self.on_wake(evt) if self.on_wake else None)

# CLI helpers to record templates
def record_template_cli(out_path: str, name: str, duration_sec: float = 1.0, sample_rate: int = 16000):
    assert sf is not None and sd is not None, "soundfile and sounddevice required"
    print(f"Recording template '{name}' to {out_path}. Speak the wakeword in 3 seconds...")
    time.sleep(3)
    NUM = int(duration_sec * sample_rate)
    print("Recording...")
    rec = sd.rec(NUM, samplerate=sample_rate, channels=1, dtype="float32")
    sd.wait()
    audio = rec[:, 0]
    # compute mfcc
    if mfcc is None:
        raise RuntimeError("python_speech_features required")
    m = mfcc(audio, samplerate=sample_rate, winlen=0.025, winstep=0.01, numcep=13)
    tpl = TemplateWakeword(name=name, mfcc_templates=[m])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    tpl.save(out_path)
    print("Saved template:", out_path)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--record-template", default=None, help="Record a template and save to path")
    parser.add_argument("--template", default=None, help="Path to template .npz to run spotter")
    parser.add_argument("--device", default=None)
    parser.add_argument("--duration", default=1.0, type=float)
    args = parser.parse_args()
    if args.record_template:
        record_template_cli(args.record_template, name=Path(args.record_template).stem, duration_sec=args.duration)
    elif args.template:
        tpl = TemplateWakeword.load(args.template)
        async def on_wake(e):
            print("WAKE:", asdict(e))
        spotter = KeywordSpotter(tpl, on_wake=on_wake)
        try:
            asyncio.run(spotter.start(device=args.device))
        except KeyboardInterrupt:
            print("Stopping")
