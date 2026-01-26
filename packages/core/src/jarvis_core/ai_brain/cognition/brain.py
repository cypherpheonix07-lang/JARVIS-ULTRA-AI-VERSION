import os
import requests
import json
from typing import Dict, Any
from jarvis_core.utils.config import config

OPENROUTER_API_KEY = config.get("llm.api_key")
MODEL = config.get("llm.model", "anthropic/claude-sonnet-4.5")
BASE_URL = "https://openrouter.ai/api/v1"

SYSTEM_PROMPT = """
You are the central AI brain of a real-time Iron-Man-style assistant (JARVIS).

You receive structured events from:
- clap detection
- wake-word recognition
- speech-to-text
- gesture recognition
- recent-project indexer
- OS automation layer

Rules:
- Think in systems, not chat
- Plan before acting
- Output ONLY strict JSON
- Never hallucinate file paths or commands
- Prefer local-first actions
- Fail safely

SCHEMA:
{
  "action": "open_recent_project | open_app | run_command | speak | noop",
  "target": "string",
  "parameters": { },
  "confidence": 0.0,
  "confirm_required": false,
  "say": "short response to speak"
}
"""

class JarvisBrain:
    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.url = f"{BASE_URL}/chat/completions"

    async def decide(self, event: Dict[str, Any]) -> Dict[str, Any]:
        payload = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(event)}
            ],
            "temperature": 0.2,
            "top_p": 0.9,
            "max_tokens": 1024
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://ultrajarvis.ai",
            "X-Title": "Ultra-Jarvis"
        }

        # Using requests within a thread to stay async-friendly in FastAPI if needed, 
        # but for simplicity using direct requests call as per user preference in executor.
        import asyncio
        loop = asyncio.get_event_loop()
        
        def _post():
            resp = requests.post(self.url, json=payload, headers=headers, timeout=60)
            resp.raise_for_status()
            return resp.json()

        result = await loop.run_in_executor(None, _post)
        content = result["choices"][0]["message"]["content"]
        
        # Strip markdown blocks if present
        if "```json" in content:
            content = content.split("```json")[-1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[-1].split("```")[0].strip()
            
        return json.loads(content)
