"""
privacy.py
Secure data wipe and privacy-related utilities.
"""

import os
import shutil
from pathlib import Path
from jarvis_core.utils.config import config

def wipe_all():
    """
    Securely deletes local embeddings, logs, and user preferences.
    In a real implementation, this would also rotate local keys.
    """
    root_dir = Path(__file__).parent.parent.parent.parent.parent.parent
    
    # 1. Paths to wipe
    paths_to_wipe = [
        root_dir / "data" / "logs",
        root_dir / "data" / "embeddings", # Future use
        root_dir / "meta" / "user_prefs.json",
        root_dir / "data" / "models_manifest.json"
    ]
    
    results = []
    for path in paths_to_wipe:
        if path.exists():
            try:
                if path.is_dir():
                    shutil.rmtree(path)
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    path.unlink()
                results.append(f"Successfully wiped: {path.name}")
            except Exception as e:
                results.append(f"Failed to wipe {path.name}: {str(e)}")
        else:
            results.append(f"Skip (not found): {path.name}")
            
    # 2. Logic to rotate/delete local keys (placeholder)
    # keychain.delete_keys()
    results.append("Local encryption keys rotate scheduled (placeholder)")
    
    return results
