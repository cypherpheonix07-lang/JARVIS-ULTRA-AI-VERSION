import asyncio
import os
from jarvis_core.input_layer.audio.clap_detector import AdvancedClapDetector
from jarvis_core.input_layer.voice.stt_client import VoiceInputClient
from jarvis_core.input_layer.voice.intent_parser import IntentParser
from jarvis_core.execution_layer.task_orchestrator.executor import ActionExecutor
from jarvis_core.session_engine.manager import SessionManager
from jarvis_core.skills.tts_manager import TTSManager

class JarvisBootstrapper:
    def __init__(self):
        self.tts = TTSManager()
        self.session = SessionManager()
        self.voice = VoiceInputClient()
        self.parser = IntentParser()
        self.executor = ActionExecutor()
        
    def on_wake_trigger(self):
        """
        The cinematic 'Daddy's home' protocol.
        """
        print("\n[STARK-OS] WAKE_TRIGGER DETECTED.")
        self.tts.speak("System online. Welcome back, sir.")
        
        # 1. Restore Session
        snapshot = self.session.restore()
        
        # 2. listen for command
        text = self.voice.record_and_transcribe(seconds=5)
        print(f"COMMAND: {text}")
        
        if text:
            # 3. Parse intent (runs async)
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                decision = loop.run_until_complete(self.parser.parse(text))
                print(f"DECISION: {decision}")
                
                # 4. Execute
                self.executor.execute(decision)
                
                # 5. Snapshot
                self.session.snapshot()
            finally:
                loop.close()
        else:
            self.tts.speak("I'm standing by, sir.")

    def run_idle_loop(self):
        detector = AdvancedClapDetector(callback_on_wake=self.on_wake_trigger)
        try:
            detector.start()
            print("[INFO] JARVIS is in idle/low-power mode. Listening for double-clap...")
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            print("[INFO] Shutting down J.A.R.V.I.S.")
            detector.stop()

if __name__ == "__main__":
    boot = JarvisBootstrapper()
    boot.run_idle_loop()
