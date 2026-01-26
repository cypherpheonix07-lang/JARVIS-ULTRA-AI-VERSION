from typing import Optional, List
from jarvis_core.integrations.links_client import LinksClient
from pathlib import Path
import json

class LinksBridge:
    """ High-level skill for J.A.R.V.I.S. to interact with LINKS Mark II """
    
    def __init__(self, port: str = '54657', key: str = 'ABC1234'):
        self.client = LinksClient(port=port, key=key)
        self.command_map_path = Path(__file__).resolve().parents[1] / "data" / "links" / "commands.json"
        self.commands = {}
        self._load_commands()

    def _load_commands(self):
        if self.command_map_path.exists():
            try:
                self.commands = json.loads(self.command_map_path.read_text())
            except Exception:
                self.commands = {}

    def execute_command(self, intent: str, params: Optional[dict] = None) -> bool:
        """ 
        Bridge a J.A.R.V.I.S. intent to a LINKS command.
        Example intents: 'volume_up', 'close_app', 'shell_explorer'
        """
        print(f"[LinksBridge] Dispatching intent: {intent}")
        
        # Mapping common intents to LINKS CallCommands
        mapping = {
            "volume_up": "turn volume up",
            "volume_down": "turn volume down",
            "mute": "mute speakers",
            "unmute": "unmute speakers",
            "open_explorer": "open windows explorer",
            "close_app": "Close Jarvis", # For exiting everything
            "monitor_off": "turn monitor off",
            "monitor_on": "turn monitor on"
        }
        
        links_cmd = mapping.get(intent)
        if links_cmd:
            self.client.call_command(links_cmd)
            return True
            
        # Fallback to emulate speech if no direct mapping exists
        if intent.startswith("emulate:"):
            phrase = intent.replace("emulate:", "")
            self.client.emulate_speech(phrase)
            return True
            
        return False

    def speak(self, text: str):
        """ Proxy speech to LINKS """
        return self.client.talk(text)

    def set_social_variable(self, name: str, value: str):
        """ Update variables shared with LINKS social/scripts """
        return self.client.set_variable(name, value)
