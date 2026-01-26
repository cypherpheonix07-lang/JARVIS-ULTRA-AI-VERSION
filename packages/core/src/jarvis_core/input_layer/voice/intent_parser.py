from typing import Dict, Any
import requests
import json
from jarvis_core.ai_brain.cognition.brain import JarvisBrain

class IntentParser:
    def __init__(self):
        # We use our upgraded Sonnet 3.5 Brain for all parsing
        self.brain = JarvisBrain()

    async def parse(self, text: str) -> Dict[str, Any]:
        """
        Uses the agentic brain to resolve intent from text.
        """
        event = {
            "source": "voice",
            "type": "speech",
            "text": text
        }
        return await self.brain.decide(event)
