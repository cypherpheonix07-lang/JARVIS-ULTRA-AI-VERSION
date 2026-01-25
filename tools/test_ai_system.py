import asyncio
import json
import requests
import sys

# Try to import websockets, or install it if missing
try:
    import websockets
except ImportError:
    print("Missing 'websockets' library. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "websockets"])
    import websockets

BACKEND_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws/events"

async def test_ai_system():
    print("\n--- UltraJarvis AI & WebSocket Diagnostic ---")
    
    # 1. Check Health
    try:
        print("\n[1/4] Checking Backend Health...")
        res = requests.get(f"{BACKEND_URL}/health", timeout=3)
        print(f"Health Response: {res.json()}")
    except Exception as e:
        print(f"FAILED: Backend health check failed: {e}")
        return

    # 2. Test LLM Chat
    try:
        print("\n[2/4] Testing Local LLM (Chat Engine)...")
        chat_payload = {"prompt": "What is the status of the Jarvis project?"}
        res = requests.post(f"{BACKEND_URL}/chat", json=chat_payload, timeout=5)
        print(f"LLM Response: {res.json()}")
    except Exception as e:
        print(f"FAILED: LLM chat test failed: {e}")

    # 3. WebSocket Handshake & Event Listen
    try:
        print("\n[3/4] Testing WebSocket Handshake...")
        async with websockets.connect(WS_URL) as ws:
            print("WebSocket Connected!")
            
            # 4. Trigger Demo Event
            print("\n[4/4] Triggering Demo Event for WebSocket Broadcast...")
            event_payload = {
                "type": "test_ping",
                "message": "AI Diagnostic Ping",
                "timestamp": 123456789
            }
            requests.post(f"{BACKEND_URL}/demo/event", json=event_payload)
            
            # Listen for the broadcast
            try:
                msg = await asyncio.wait_for(ws.recv(), timeout=5)
                data = json.loads(msg)
                print(f"Received Broadcast: {data}")
                if data.get("type") == "test_ping":
                    print("\nSUCCESS: All AI and WebSocket checks passed!")
                else:
                    print(f"\nWARNING: Received unexpected message: {data}")
            except asyncio.TimeoutError:
                print("\nFAILED: WebSocket did not receive broadcast in time.")
                
    except Exception as e:
        print(f"FAILED: WebSocket connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_ai_system())
