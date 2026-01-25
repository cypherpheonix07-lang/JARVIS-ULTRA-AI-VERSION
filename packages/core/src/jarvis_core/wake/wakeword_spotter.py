# simple MFCC template-based wakeword spotter
import numpy as np
from python_speech_features import mfcc
from scipy.spatial.distance import cdist
import soundfile as sf
from pathlib import Path

TEMPLATE_DIR = Path('data/wake_templates')
TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)

def compute_mfcc(wav_path, samplerate=16000, numcep=13):
    sig, sr = sf.read(wav_path)
    if sr != samplerate:
        import resampy
        sig = resampy.resample(sig, sr, samplerate)
    mf = mfcc(sig, samplerate, numcep=numcep)
    return mf

def dtw_distance(m1, m2):
    D = cdist(m1, m2, metric='euclidean')
    n, m = D.shape
    dp = np.full((n+1, m+1), np.inf)
    dp[0,0] = 0.0
    for i in range(1, n+1):
        for j in range(1, m+1):
            cost = D[i-1,j-1]
            dp[i,j] = cost + min(dp[i-1,j], dp[i,j-1], dp[i-1,j-1])
    return dp[n,m]

class WakewordSpotter:
    def __init__(self, template_wav: str, threshold: float = 250.0):
        self.template = compute_mfcc(template_wav)
        self.template = (self.template - np.mean(self.template)) / (np.std(self.template)+1e-9)
        self.threshold = threshold

    def match(self, wav_path: str):
        mf = compute_mfcc(wav_path)
        mf = (mf - np.mean(mf)) / (np.std(mf)+1e-9)
        dist = dtw_distance(self.template, mf)
        return (dist < self.threshold, float(dist))
