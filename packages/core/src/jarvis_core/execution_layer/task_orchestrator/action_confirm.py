import uuid
import time
from typing import Dict, Any, List
from threading import Lock

_lock = Lock()
_pending: Dict[str, Dict[str, Any]] = {}

def create_pending(action_dict: Dict[str, Any], reason: str = "") -> str:
    with _lock:
        aid = uuid.uuid4().hex
        _pending[aid] = {
            "id": aid,
            "action": action_dict,
            "created_at": time.time(),
            "reason": reason,
        }
        return aid

def get_pending(aid: str) -> Dict[str, Any]:
    with _lock:
        return _pending.get(aid)

def pop_pending(aid: str) -> Dict[str, Any]:
    with _lock:
        return _pending.pop(aid, None)

def list_pending() -> List[Dict[str, Any]]:
    with _lock:
        return list(_pending.values())
