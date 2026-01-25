import pyttsx3
import threading

class TTSManager:
    def __init__(self):
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)
            self.engine.setProperty('volume', 0.9)
        except Exception as e:
            print('TTS init failed', e)
            self.engine = None

    def speak(self, text: str, block: bool = False):
        if not self.engine:
            print('TTS:', text)
            return
        def _s():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print('TTS error', e)
        if block:
            _s()
        else:
            threading.Thread(target=_s, daemon=True).start()
