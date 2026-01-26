import pickle
import os
import time
from pathlib import Path
from jarvis_core.utils.config import config

# Note: Using project-wide path resolution
SESSION_FILE = Path(os.getcwd()) / "data" / "session_snapshot.pkl"
SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)

class SessionManager:
    def snapshot(self):
        """
        Save a simple snapshot of the current workspace state.
        In a full implementation, this would poll the IDE or OS for open files/windows.
        """
        snapshot_data = {
            "cwd": os.getcwd(),
            "timestamp": time.time(),
            "active_mode": "JARVIS_ACTIVE"
        }
        with open(SESSION_FILE, "wb") as f:
            pickle.dump(snapshot_data, f)
        print("[INFO] Session snapshot secured.")

    def restore(self):
        """
        Restores the previous session context.
        """
        if not SESSION_FILE.exists():
            print("[WARN] No session snapshot found.")
            return None
        
        with open(SESSION_FILE, "rb") as f:
            snapshot_data = pickle.load(f)
        
        print(f"[INFO] Restoring session from {time.ctime(snapshot_data['timestamp'])}")
        return snapshot_data
