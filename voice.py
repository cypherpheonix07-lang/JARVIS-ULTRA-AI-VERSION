import gtts
import playsound
import os
import time
import numpy as np
import pyaudio
from python_speech_features import mfcc
from scipy.io import wavfile
from scipy.signal import resample_poly

def gttsSpeak(query):
    text = query
    lang = "en"
    if any(x in text for x in ["क्या", "नमस्ते", "हिंदी"]):
        lang = "hi"
    sound = gtts.gTTS(text, lang=lang)
    base_dir = os.path.dirname(__file__)
    out_dir = os.path.join(base_dir, "tmp_audio")
    if not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    fname = f"jarvis_{int(time.time()*1000)}.mp3"
    fpath = os.path.join(out_dir, fname)
    sound.save(fpath)
    playsound.playsound(fpath)

def record_audio(seconds=3, rate=16000):
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=rate, input=True, frames_per_buffer=1024)
    frames = []
    for _ in range(int(rate / 1024 * seconds)):
        data = stream.read(1024)
        frames.append(np.frombuffer(data, dtype=np.int16))
    stream.stop_stream()
    stream.close()
    p.terminate()
    return np.concatenate(frames) if frames else np.zeros(1, dtype=np.int16)

def mfccVector(audio, rate=16000):
    sig = audio.astype(np.float32)
    feats = mfcc(sig, rate, numcep=13, nfilt=26, nfft=512)
    v = np.mean(feats, axis=0)
    n = np.linalg.norm(v)
    return v / n if n != 0 else v

def load_wav_mono(path, rate=16000):
    sr, data = wavfile.read(path)
    if data.ndim == 2:
        data = data.mean(axis=1)
    if sr != rate:
        data = resample_poly(data.astype(np.float32), rate, sr)
    data = np.clip(data, -32768, 32767)
    return data.astype(np.int16)


def winSpeak(query):
    import win32com.client
    speakar = win32com.client.Dispatch("SAPI.SpVoice")
    speakar.Speak(query)

# winSpeak("aisha")



# from vosk import Model,KaldiRecognizer
# import pyaudio
#
# model = Model("./vosk/vosk-model-small-en-in-0.4")
# recognizer = KaldiRecognizer(model, 16000)
#
# mic = pyaudio.PyAudio()
# stream = mic.open(rate=1600, channels=1, format=pyaudio.paInt16, input=True,
#                   frames_per_buffer=8192)
# stream.start_stream()
# while True:
#     data = stream.read(4096)
#     if recognizer.AcceptWaveform(data):
#         print(recognizer.Result())
