from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Body, BackgroundTasks, HTTPException, Query, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import asyncio
import json
import os
import time
import shutil
import uuid
import datetime
from pathlib import Path
from pydantic import BaseModel
from typing import Optional

# ensure import path:
try:
    from jarvis_core import privacy
except Exception:
    # if module path not set, try relative import
    import importlib, sys, os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
    from jarvis_core import privacy

from jarvis_core.skills.file_manager import FileManager
from jarvis_core.llm_adapter.local_llm import LocalLLM
from jarvis_core.llm_adapter.open_router_llm import OpenRouterLLM
from jarvis_core.utils.config import config as jarvis_config
from jarvis_core.skills import ide_manager, recent_projects, tts_manager
from jarvis_core.wakeword.manager import WakeManager, WakeState
from jarvis_core.skills.links_bridge import LinksBridge
from jarvis_core.utils.paths import REPO_ROOT

from jarvis_core.ai_brain.cognition.brain import JarvisBrain
from jarvis_core.ai_brain.cognition.schemas import JarvisAction
from jarvis_core.execution_layer.task_orchestrator.executor import ActionExecutor
from jarvis_core.execution_layer.task_orchestrator import action_confirm

app = FastAPI(title="UltraJarvis Advanced Backend")

# CORS config
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

clients = set()

# Initialize components
# Initialize components
file_manager = FileManager([REPO_ROOT]) 

# Dynamic LLM Initialization
llm_provider = jarvis_config.get("llm.provider", "local")
if llm_provider == "openrouter":
    api_key = jarvis_config.get("llm.api_key")
    model = jarvis_config.get("llm.model", "google/gemini-2.0-flash-001")
    llm = OpenRouterLLM(api_key=api_key, model=model)
else:
    llm = LocalLLM(os.path.join(REPO_ROOT, "models", "llm", "ggml-model-q4.bin"))

tts = tts_manager.TTSManager()
memory = recent_projects.RecentProjects()
links_bridge = LinksBridge() # Unified Hardware Bridge
brain = JarvisBrain()

# Gesture Data Store
GESTURE_DATA_DIR = REPO_ROOT / "data" / "gestures"
GESTURE_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Cinematic Wake FSM
async def on_wake_state_change(state: WakeState):
    print(f"State transition: {state.value}")
    if state == WakeState.AWAKENING:
        tts.speak("Yes?")
    elif state == WakeState.LISTENING:
        tts.speak("I am listening.")
    await broadcast_event({"type": "state_change", "state": state.value, "timestamp": time.time()})

wake_manager = WakeManager(on_state_change=lambda s: asyncio.create_task(on_wake_state_change(s)))

# Metrics
METRICS = {
    "events": 0,
    "searches": 0,
    "chats": 0,
    "wake_confirmations": 0
}

class WipeRequest(BaseModel):
    confirm_phrase: str

import psutil

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(asyncio.to_thread(file_manager.scan_recent))
    if os.path.exists(llm.model_path):
        asyncio.create_task(asyncio.to_thread(llm.load))
    # Start telemetry loop
    asyncio.create_task(telemetry_loop())

async def telemetry_loop():
    """Broadcast system metrics to the HUD every second"""
    while True:
        try:
            now = datetime.datetime.now()
            metrics = {
                "type": "telemetry",
                "cpu": psutil.cpu_percent(),
                "ram": psutil.virtual_memory().percent,
                "timestamp": time.time(),
                "date": {
                    "day": str(now.day).zfill(2),
                    "month": now.strftime("%B").upper(),
                    "year": now.year,
                    "time": now.strftime("%H:%M:%S")
                }
            }
            await broadcast_event(metrics)
        except Exception as e:
            print(f"Telemetry Error: {e}")
        await asyncio.sleep(1.0)

@app.websocket('/ws/events')
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            data = await ws.receive_text()
            METRICS["events"] += 1
            await ws.send_text(json.dumps({"echo": data}))
    except WebSocketDisconnect:
        clients.remove(ws)

async def broadcast_event(evt: dict):
    METRICS["events"] += 1
    for ws in list(clients):
        try:
            await ws.send_text(json.dumps(evt))
        except Exception:
            clients.remove(ws)

@app.post('/event')
async def handle_jarvis_event(event: dict, background_tasks: BackgroundTasks):
    """
    Main event entry point for agentic intent resolution.
    """
    # Ask brain for decision
    decision = await brain.decide(event)
    try:
        action = JarvisAction(**decision)
    except Exception:
        # return raw decision for debugging
        await broadcast_event({"evt":"decision_raw","payload":decision})
        return {"status":"error","detail":"invalid action schema"}

    # If action requires confirmation OR low confidence, create pending
    confirm_required = decision.get("confirm_required", False) or (action.confidence < 0.75)
    if confirm_required:
        aid = action_confirm.create_pending(action.dict(), reason="low_confidence" if action.confidence < 0.75 else "explicit")
        # prompt user via TTS + UI
        prompt = action.say or f"Action requires confirmation: {action.action}. Say confirm to proceed or cancel to abort."
        tts.speak(prompt)
        # broadcast pending action to UI
        asyncio.create_task(broadcast_event({"evt":"action_pending","id":aid,"action":action.dict(),"prompt":prompt}))
        return {"status":"confirmation_required","id":aid}

    # otherwise execute safe actions via centralized executor
    executor = ActionExecutor()
    executor.execute(action.dict())
    
    return {"status":"ok","executed": action.action}

@app.post('/action/confirm')
async def confirm_action(payload: dict):
    """
    payload: {"id": "<pending-id>", "confirm": true}
    """
    aid = payload.get("id")
    confirm = payload.get("confirm", True)
    pending = action_confirm.pop_pending(aid)
    if not pending:
        raise HTTPException(status_code=404, detail="pending action not found")
    
    action_data = pending["action"]
    if not confirm:
        await broadcast_event({"evt":"action_cancelled","id":aid,"action":action_data})
        tts.speak("Action cancelled.")
        return {"status":"cancelled"}
    
    # execute the action via centralized executor
    executor = ActionExecutor()
    executor.execute(action_data)
    
    return {"status":"executed"}

@app.post('/demo/event')
async def demo_event(payload: dict):
    # Bridge demo events to WakeManager for testing
    evt_type = payload.get("type")
    
    if evt_type == "transcription":
        text = payload.get("text", "")
        if wake_manager.on_transcription(text):
            # If transcription was a command in LISTENING state
            if wake_manager.state == WakeState.BUSY:
                # Trigger agentic event flow instead of legacy hardcoded blocks
                asyncio.create_task(handle_jarvis_event({"source":"audio", "type":"speech", "text":text}, None))
                wake_manager.finish_command()
                METRICS["wake_confirmations"] += 1

    asyncio.create_task(broadcast_event(payload))
    return {"ok": True}

@app.get('/files/recent')
async def get_recent_files():
    return file_manager.index

@app.get('/files/search')
async def search_files(q: str):
    return file_manager.search(q)

@app.post('/files/open')
async def open_file(payload: dict = Body(...)):
    path = payload.get("path")
    if path:
        success = file_manager.open_file(path)
        return {"success": success}
    return {"success": False}

@app.post('/chat')
async def chat(prompt: str = Body(..., embed=True)):
    system_prompt = (
        "MISSION PARAMETERS: PROJECT JATAYAVU (J.A.R.V.I.S. MODE)\n"
        "IDENTITY: You are J.A.R.V.I.S. Sophisticated, eloquent, witty, loyal.\n"
        "ECOSYSTEM: You are connected to a 'LINKS Mark II' engine for hardware/OS tasks.\n"
        "CAPABILITIES: You can delegate commands like 'volume up', 'open explorer', 'monitor off'.\n"
        "PROTOCOL: Do NOT use 'as an AI'. Be brief. Data first, then analysis. Be proactive."
    )
    
    # Check if LLM supports system prompts directly (like OpenRouter)
    if hasattr(llm, 'generate'):
        if isinstance(llm, OpenRouterLLM):
            response = await asyncio.to_thread(llm.generate, prompt, system_prompt=system_prompt)
        else:
            # Fallback for local LLM (merge system context)
            full_prompt = f"{system_prompt}\n\nUser: {prompt}\nJarvis:"
            response = await asyncio.to_thread(llm.generate, full_prompt)
    else:
        response = "Error: LLM engine misconfigured."

    # Force persona formatting
    if "Jarvis:" in response:
        response = response.split("Jarvis:")[-1].strip()
    return {"response": response}

@app.get('/')
async def root():
    return HTMLResponse('<h3>UltraJarvis Advanced Backend Running.</h3>')
