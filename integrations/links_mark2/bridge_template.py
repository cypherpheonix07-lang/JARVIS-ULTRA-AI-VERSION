# Template for bridging J.A.R.V.I.S. events to LINKS Mark II
import requests
import json

LINKS_API_URL = "http://localhost:54321/api" # Default LINKS Web API port

def send_to_links(command_name, payload=None):
    """Send a command to the LINKS Mark II engine."""
    try:
        data = {
            "command": command_name,
            "data": payload or {}
        }
        res = requests.post(f"{LINKS_API_URL}/custom", json=data, timeout=2)
        return res.status_code == 200
    except Exception as e:
        print(f"LINKS Bridge Error: {e}")
        return False

if __name__ == "__main__":
    # Example: Triggering a LINKS system command from J.A.R.V.I.S.
    if send_to_links("WelcomeHome"):
        print("LINKS: WelcomeHome command dispatched.")
