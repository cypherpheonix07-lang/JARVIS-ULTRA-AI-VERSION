import asyncio
import time
from enum import Enum
from typing import Callable, Optional

class WakeState(Enum):
    IDLE = "IDLE"
    AWAKENING = "AWAKENING"
    LISTENING = "LISTENING"
    BUSY = "BUSY"

class WakeManager:
    def __init__(self, 
                 wake_phrases=["daddy's home", "jarvis wake up"], 
                 timeout_sec=7.0,
                 on_state_change: Optional[Callable[[WakeState], None]] = None):
        self.state = WakeState.IDLE
        self.wake_phrases = [p.lower() for p in wake_phrases]
        self.timeout_sec = timeout_sec
        self.on_state_change = on_state_change
        self.last_state_time = time.time()
        self._timeout_task: Optional[asyncio.Task] = None

    def _set_state(self, new_state: WakeState):
        if self.state == new_state:
            return
        print(f"[WakeManager] {self.state.value} -> {new_state.value}")
        self.state = new_state
        self.last_state_time = time.time()
        
        if self._timeout_task:
            self._timeout_task.cancel()
            self._timeout_task = None
            
        if self.on_state_change:
            self.on_state_change(new_state)

    async def _handle_timeout(self, state_to_check: WakeState):
        await asyncio.sleep(self.timeout_sec)
        if self.state == state_to_check:
            print(f"[WakeManager] Timeout in {state_to_check.value}. Returning to IDLE.")
            self._set_state(WakeState.IDLE)

    def on_transcription(self, text: str) -> bool:
        """Process transcribed text based on current state.
        Returns True if a command was handled.
        """
        text = text.lower().strip()
        
        if self.state == WakeState.IDLE or self.state == WakeState.AWAKENING:
            if any(p in text for p in self.wake_phrases):
                print(f"[WakeManager] Wake phrase confirmed: '{text}'")
                self._set_state(WakeState.LISTENING)
                self._timeout_task = asyncio.create_task(self._handle_timeout(WakeState.LISTENING))
                return True
            else:
                if self.state == WakeState.AWAKENING:
                    print(f"[WakeManager] Ignored: '{text}' (not a wake phrase)")
                
        elif self.state == WakeState.LISTENING:
            print(f"[WakeManager] Processing command: '{text}'")
            # We transition to BUSY while the command router does its thing
            self._set_state(WakeState.BUSY)
            # Command processing is expected to call finish_command() when done
            return True
            
        return False

    def finish_command(self):
        """Reset to IDLE after command execution."""
        if self.state == WakeState.BUSY:
            self._set_state(WakeState.IDLE)

    def is_active(self) -> bool:
        return self.state != WakeState.IDLE
