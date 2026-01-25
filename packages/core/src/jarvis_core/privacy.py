import os
import shutil
import time
import json
from pathlib import Path
from typing import List

# configure your local data paths here
ROOT = Path(__file__).resolve().parents[3]  # points to packages/core/src/
# Adjusting ROOT because Path(__file__) is in jarvis_core/privacy.py
# File: packages/core/src/jarvis_core/privacy.py
# resolve().parents[0] -> jarvis_core
# resolve().parents[1] -> src
# resolve().parents[2] -> core
# resolve().parents[3] -> packages
# We want ROOT to be the project root for consistency with the bundle's logic.
REPO_ROOT = Path(__file__).resolve().parents[4] 

DATA_DIR = REPO_ROOT / 'data'
EMBEDDINGS_DB = DATA_DIR / 'embeddings.db'
LOGS_DIR = DATA_DIR / 'logs'
USER_PREFS = DATA_DIR / 'user_prefs.json'
MODELS_DIR = REPO_ROOT / 'models'

# The exact confirmation phrase required to execute wipe_all
DEFAULT_CONFIRMATION = 'I UNDERSTAND AND WANT TO WIPE'

def _secure_delete_file(path: Path, passes: int = 1) -> None:
    """Best-effort overwrite & delete. Cross-platform secure-delete is tricky; this does a basic overwrite."""
    try:
        if not path.exists():
            return
        size = path.stat().st_size
        with open(path, 'r+b') as f:
            for _ in range(passes):
                f.seek(0)
                f.write(b'\0' * size)
                f.flush()
                f.seek(0)
        path.unlink()
    except Exception:
        # fallback: try to remove file
        try:
            path.unlink()
        except Exception:
            pass

def wipe_all(confirm_phrase: str) -> dict:
    """Wipe local data. Requires exact confirmation phrase.
    Returns a dict with results.
    """
    if confirm_phrase != DEFAULT_CONFIRMATION:
        return {"ok": False, "reason": "confirmation phrase mismatch"}

    results = {"removed": [], "errors": []}

    # stop-gap: App should stop services before wipe; we assume caller handled that.

    # remove embeddings DB
    try:
        if EMBEDDINGS_DB.exists():
            _secure_delete_file(EMBEDDINGS_DB)
            results["removed"].append(str(EMBEDDINGS_DB))
    except Exception as e:
        results["errors"].append(f"embeddings:{e}")

    # remove logs
    try:
        if LOGS_DIR.exists():
            shutil.rmtree(LOGS_DIR, ignore_errors=True)
            results["removed"].append(str(LOGS_DIR))
    except Exception as e:
        results["errors"].append(f"logs:{e}")

    # remove user prefs
    try:
        if USER_PREFS.exists():
            _secure_delete_file(USER_PREFS)
            results["removed"].append(str(USER_PREFS))
    except Exception as e:
        results["errors"].append(f"prefs:{e}")

    # rotate (regenerate) local encryption key placeholder
    try:
        # TODO: Implement real key rotation with passphrase-based keystore.
        keyfile = DATA_DIR / 'local_key.bin'
        if keyfile.exists():
            _secure_delete_file(keyfile)
        mkdir_if_not_exists(DATA_DIR)
        keyfile.write_bytes(os.urandom(32))
        results["removed"].append(str(keyfile))
    except Exception as e:
        results["errors"].append(f"keyrotate:{e}")

    return {"ok": True, "details": results}

def mkdir_if_not_exists(path: Path):
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)

# helper to list data files (for UI)
def list_data_files() -> List[str]:
    out = []
    if DATA_DIR.exists():
        for p in DATA_DIR.rglob('*'):
            if p.is_file():
                out.append(str(p.relative_to(REPO_ROOT)))
    return out
