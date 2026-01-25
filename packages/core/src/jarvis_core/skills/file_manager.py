"""
file_manager.py
Index user directories and provide semantic search for recent works.
"""

import os
import time
import json
from pathlib import Path
from typing import List, Dict, Optional

class FileManager:
    def __init__(self, root_paths: List[str]):
        self.root_paths = [Path(p) for p in root_paths]
        self.index = []

    def scan_recent(self, limit: int = 50):
        """Scan directories for recently modified files."""
        files = []
        for root in self.root_paths:
            if not root.exists():
                continue
            for path in root.rglob('*'):
                if path.is_file() and not any(part.startswith('.') for part in path.parts):
                    try:
                        mtime = path.stat().st_mtime
                        files.append({
                            "name": path.name,
                            "path": str(path.absolute()),
                            "mtime": mtime,
                            "type": path.suffix
                        })
                    except Exception:
                        continue
        
        # Sort by modification time
        files.sort(key=lambda x: x['mtime'], reverse=True)
        self.index = files[:limit]
        return self.index

    def search(self, query: str) -> List[Dict]:
        """Simple keyword search (placeholder for semantic search)."""
        query = query.lower()
        return [f for f in self.index if query in f['name'].lower()]

    def open_file(self, file_path: str):
        """Cross-platform open file."""
        import platform
        import subprocess

        try:
            if platform.system() == 'Darwin':       # macOS
                subprocess.call(('open', file_path))
            elif platform.system() == 'Windows':    # Windows
                os.startfile(file_path)
            else:                                   # Linux
                subprocess.call(('xdg-open', file_path))
            return True
        except Exception:
            return False

if __name__ == "__main__":
    # Demo
    fm = FileManager([os.path.expanduser("~/Documents")])
    recent = fm.scan_recent(5)
    print("Recent files:", json.dumps(recent, indent=2))
