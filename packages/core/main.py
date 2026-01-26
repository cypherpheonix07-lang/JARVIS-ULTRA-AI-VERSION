"""
Main glue: clap -> wake window -> wakephrase check -> command handling
"""
import time
import os
import queue
import threading
import shutil
import subprocess
import sys
import io
from pathlib import Path

# Fix import paths to match project structure
try:
    from jarvis_core.wake.clap_detector import ClapDetector
    from jarvis_core.wake.wakeword_spotter import WakewordSpotter
    from jarvis_core.asr.whisper_engine import WhisperEngine
    from jarvis_core.skills.tts_manager import TTSManager
    from jarvis_core.skills.recent_projects import RecentProjects
    from jarvis_core.multimodal.gesture_listener import GestureListener
    from jarvis_core.skills.links_bridge import LinksBridge
    from jarvis_core.utils.paths import REPO_ROOT
except ImportError:
    import sys
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
    from jarvis_core.wake.clap_detector import ClapDetector
    from jarvis_core.wake.wakeword_spotter import WakewordSpotter
    from jarvis_core.asr.whisper_engine import WhisperEngine
    from jarvis_core.skills.tts_manager import TTSManager
    from jarvis_core.skills.recent_projects import RecentProjects
    from jarvis_core.multimodal.gesture_listener import GestureListener
    from jarvis_core.skills.links_bridge import LinksBridge
    from jarvis_core.utils.paths import REPO_ROOT
from scipy.io.wavfile import write
import requests

SAMPLE_RATE = 16000
WAKE_WINDOW = 8.0
WAKE_PHRASES = ["daddy's home", "jarvis wake up"]
WAKE_TEMPLATE = REPO_ROOT / 'data' / 'wake_templates' / 'daddys_home.wav'
BACKEND_URL = "http://127.0.0.1:8000"

# instantiate components
tts = TTSManager()
recent = RecentProjects()
whisper = WhisperEngine()
links = LinksBridge()
clap_events = queue.Queue()
gesture_q = queue.Queue()

# wakeword spotter: only if template exists
spotter = None
if WAKE_TEMPLATE.exists():
    spotter = WakewordSpotter(str(WAKE_TEMPLATE))
else:
    print(f"WARNING: Wake template not found at {WAKE_TEMPLATE}")

# helper to notify backend
def notify_backend(evt: dict):
    try:
        requests.post(f"{BACKEND_URL}/demo/event", json=evt, timeout=1)
    except Exception:
        pass

# clap detector callback
wake_state = { 'last_wake': 0 }

def on_clap(evt):
    print(f"CLAP EVENT: {evt.get('pattern')}")
    notify_backend(evt)
    clap_events.put(evt)

clap = ClapDetector(on_event_cb=on_clap)

# gesture listener start
gesture_listener = GestureListener(out_queue=gesture_q)
gesture_listener.start()

# helper to record a short wav
def record_short(seconds=1.2, out='command.wav'):
    print(f"Recording {seconds}s...")
    rec = sd.rec(int(seconds * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='float32')
    sd.wait()
    write(out, SAMPLE_RATE, rec)
    return out

# main loop (non-blocking threads)
def clap_consumer():
    while True:
        evt = clap_events.get()
        if evt is None:
            break
        if evt.get('pattern') == 'single':
            # Protocol: Flicker reticle and say nothing
            wake_state['last_wake'] = time.time()
            notify_backend({"type": "flicker", "status": "waking"})
            print('Wake window opened (Silent Initialization)')
        elif evt.get('pattern') == 'double':
            # Shortcut still active as a secondary protocol
            tts.speak('Restoring state, sir.')
            path = recent.open_most_recent()
            if path:
                tts.speak(f'Project {Path(path).name} is online.')

threading.Thread(target=clap_consumer, daemon=True).start()

# gesture consumer
def gesture_consumer():
    while True:
        g = gesture_q.get()
        if g is None:
            break
        if g.get('type') == 'wave':
            print("GESTURE: Wave detected")
            notify_backend(g)
            tts.speak('Gesture recognized. Bringing systems up.')
            recent.open_most_recent()

threading.Thread(target=gesture_consumer, daemon=True).start()

def main_loop():
    print('JARVIS CORE READY (J.A.R.V.I.S. MODE). Clap once to initialize.')
    
    clap_thread = threading.Thread(target=clap.start_blocking, daemon=True)
    clap_thread.start()

    try:
        while True:
            now = time.time()
            if (now - wake_state.get('last_wake', 0)) < WAKE_WINDOW:
                # Signal processing state for HUD pulse
                notify_backend({"type": "system_state", "mode": "processing"})
                
                temp = record_short(1.5, out='wake_check.wav')
                matched = False
                if spotter:
                    ok, score = spotter.match(temp)
                    if ok: matched = True
                else:
                    txt = whisper.transcribe(temp)
                    for p in WAKE_PHRASES:
                        if p in txt:
                            matched = True
                            break
                
                if matched:
                    # Protocol: Specific Response & Auto-Open
                    tts.speak("Welcome home, sir. Shall I bring up where we left off?")
                    notify_backend({"type": "transcription", "text": "Welcome home, sir."})
                    
                    # Automate project restoration
                    print("Restoring last session...")
                    recent.open_most_recent()
                    
                    # Enter Active Collaboration (record next command)
                    cmdfile = record_short(4.0, out='command.wav')
                    notify_backend({"type": "system_state", "mode": "processing"}) # Pulse fast while transcribing
                    cmdtxt = whisper.transcribe(cmdfile)
                    print('CMD:', cmdtxt)
                    notify_backend({"type": "transcription", "text": cmdtxt})
                    
                    if 'open' in cmdtxt and ('code' in cmdtxt or 'vscode' in cmdtxt):
                        tts.speak('Accessing the codebase.')
                        subprocess.Popen(['code'], shell=True)
                    elif 'volume' in cmdtxt:
                        if 'up' in cmdtxt:
                            links.execute_command('volume_up')
                            tts.speak('Volume increased, sir.')
                        elif 'down' in cmdtxt:
                            links.execute_command('volume_down')
                            tts.speak('Volume decreased, sir.')
                    elif 'status' in cmdtxt or 'system' in cmdtxt:
                        tts.speak('All systems are operational and performing within designated parameters.')
                    else:
                        # Witty proactive failure
                        tts.speak('I believe I may have misheard you, sir. Perhaps a diagnostic is in order?')
                    
                    # Return to idle state for HUD
                    notify_backend({"type": "system_state", "mode": "idle"})
                    wake_state['last_wake'] = 0
                else:
                    notify_backend({"type": "system_state", "mode": "idle"})
                    print('Wake phrase not detected.')
                
                time.sleep(0.5)
            else:
                time.sleep(0.12)
    except KeyboardInterrupt:
        print("Shutting down core...")
        clap.stop()
        gesture_listener.stop()

if __name__ == '__main__':
    # Ensure stdout handles UTF-8 correctly
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main_loop()
