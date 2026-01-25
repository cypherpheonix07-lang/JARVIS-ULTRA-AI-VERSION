"""
plugin_manager.py
Hardened plugin loader with process-level isolation (partial sandbox).
"""

import os
import json
import importlib.util
from pathlib import Path
from typing import Dict, Any, List
import multiprocessing
import queue

class SandboxedPlugin(multiprocessing.Process):
    def __init__(self, name: str, entry_file: Path, manifest: dict):
        super().__init__()
        self.name = name
        self.entry_file = entry_file
        self.manifest = manifest
        self.input_queue = multiprocessing.Queue()
        self.output_queue = multiprocessing.Queue()
        self.stop_event = multiprocessing.Event()

    def run(self):
        """Plugin execution loop in a separate process."""
        print(f"[Plugin:{self.name}] Initializing sandbox...")
        
        # In a real sandbox, we would use seccomp, namespaces, or run as a restricted user.
        # Here we just isolate the Python environment.
        
        spec = importlib.util.spec_from_file_location(self.name, str(self.entry_file))
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(module)
                # Assume plugin has an 'on_load' or similar
                if hasattr(module, 'run_plugin'):
                    module.run_plugin(self.input_queue, self.output_queue, self.stop_event)
                else:
                    print(f"[Plugin:{self.name}] Error: No 'run_plugin' entry point found.")
            except Exception as e:
                print(f"[Plugin:{self.name}] Critical Failure: {e}")

class PluginManager:
    def __init__(self, plugin_dir: str):
        self.plugin_dir = Path(plugin_dir)
        self.active_plugins: Dict[str, SandboxedPlugin] = {}
        self._ensure_dir()

    def _ensure_dir(self):
        self.plugin_dir.mkdir(parents=True, exist_ok=True)

    def verify_manifest(self, plugin_path: Path) -> bool:
        manifest_path = plugin_path / "manifest.json"
        if not manifest_path.exists(): return False
        try:
            with open(manifest_path, 'r') as f:
                data = json.load(f)
                return all(field in data for field in ["name", "version", "entry"])
        except Exception: return False

    def load_all(self):
        for item in self.plugin_dir.iterdir():
            if item.is_dir() and self.verify_manifest(item):
                self._start_plugin(item)

    def _start_plugin(self, path: Path):
        with open(path / "manifest.json", 'r') as f:
            manifest = json.load(f)
        
        name = manifest["name"]
        entry_file = path / manifest["entry"]
        
        if not entry_file.exists(): return

        p = SandboxedPlugin(name, entry_file, manifest)
        p.start()
        self.active_plugins[name] = p
        print(f"Spawned isolated plugin process: {name} (PID: {p.pid})")

    def stop_all(self):
        for p in self.active_plugins.values():
            p.stop_event.set()
            p.terminate()
            p.join()

if __name__ == "__main__":
    # Test stub
    pm = PluginManager("./plugins")
    pm.load_all()
