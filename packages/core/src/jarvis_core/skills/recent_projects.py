from pathlib import Path
import json
import shutil
import subprocess
import sys
import os

class RecentProjects:
    def __init__(self, search_paths=None, store_path=None):
        if search_paths is None:
            home = Path.home()
            search_paths = [
                home / 'Projects', 
                home / 'projects', 
                home / 'Documents',
                home / 'OneDrive' / 'Desktop' / 'CODING PROJECTS'
            ]
        self.search_paths = [Path(p) for p in search_paths if Path(p).exists()]
        
        if store_path is None:
            # Recompute repo root relative to this file
            repo_root = Path(__file__).resolve().parents[4]
            store_path = repo_root / 'data' / 'recent_projects.json'
            
        self.store_path = Path(store_path)
        self.data = {'projects': []}
        self._load()

    def _load(self):
        if self.store_path.exists():
            try:
                self.data = json.loads(self.store_path.read_text())
            except Exception:
                self.data = {'projects': []}

    def _save(self):
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        self.store_path.write_text(json.dumps(self.data, indent=2))

    def index_projects(self):
        found = []
        for base in self.search_paths:
            print(f"[RecentProjects] Indexing: {base}")
            try:
                # Use recursive glob for project markers
                for p in base.rglob('*'):
                    if p.is_dir():
                        if (p / '.git').exists() or (p / 'pyproject.toml').exists() or (p / 'package.json').exists() or any(p.glob('*.code-workspace')):
                            try:
                                mtime = p.stat().st_mtime
                                found.append({'path': str(p), 'mtime': mtime, 'name': p.name})
                            except Exception:
                                pass
            except Exception as e:
                print(f"[RecentProjects] Scan error in {base}: {e}")
                
        found.sort(key=lambda x: x['mtime'], reverse=True)
        self.data['projects'] = found
        self._save()
        return found

    def get_top(self, n=5):
        if not self.data.get('projects'):
            self.index_projects()
        return self.data.get('projects', [])[:n]

    def open_most_recent(self):
        top = self.get_top(1)
        if not top:
            return None
        p = Path(top[0]['path'])
        try:
            if shutil.which('code'):
                subprocess.Popen(['code', str(p)], shell=True)
            else:
                if sys.platform.startswith('win'):
                    os.startfile(str(p))
                elif sys.platform == 'darwin':
                    subprocess.Popen(['open', str(p)])
                else:
                    subprocess.Popen(['xdg-open', str(p)])
            return str(p)
        except Exception as e:
            print('open_most_recent error', e)
            return None
