import os
import sys
from pathlib import Path

def get_repo_root() -> Path:
    """ 
    Finds the absolute project root by traversing up from this file 
    until we find the .git or the root package.json.
    """
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / '.git').exists() or (parent / 'package.json').exists():
            return parent
    # Fallback to a depth-based resolution if no root markers found (unlikely)
    return current.parents[3] 

REPO_ROOT = get_repo_root()
DATA_DIR = REPO_ROOT / 'data'
MODELS_DIR = REPO_ROOT / 'models'
PACKAGES_DIR = REPO_ROOT / 'packages'

def ensure_dirs():
    """ Ensure all standard directories exist """
    for d in [DATA_DIR, MODELS_DIR, DATA_DIR / 'logs', DATA_DIR / 'gestures', DATA_DIR / 'wake_templates']:
        d.mkdir(parents=True, exist_ok=True)
