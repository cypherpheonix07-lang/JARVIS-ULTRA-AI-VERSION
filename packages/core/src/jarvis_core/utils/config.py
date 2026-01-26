"""
config.py
Centralized configuration loader for jarvis_core.
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict

from jarvis_core.utils.paths import REPO_ROOT

DEFAULT_CONFIG_PATH = REPO_ROOT / "configs" / "default.yml"

class Config:
    _instance = None
    _config: Dict[str, Any] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
            cls._instance._load()
        return cls._instance

    def _load(self):
        path = os.getenv("JARVIS_CONFIG", str(DEFAULT_CONFIG_PATH))
        if os.path.exists(path):
            with open(path, 'r') as f:
                self._config = yaml.safe_load(f) or {}
        else:
            print(f"Warning: Config file not found at {path}. Using defaults.")

    def get(self, key_path: str, default: Any = None) -> Any:
        parts = key_path.split('.')
        val = self._config
        for p in parts:
            if isinstance(val, dict) and p in val:
                val = val[p]
            else:
                return default
        return val

# Global singleton
config = Config()
