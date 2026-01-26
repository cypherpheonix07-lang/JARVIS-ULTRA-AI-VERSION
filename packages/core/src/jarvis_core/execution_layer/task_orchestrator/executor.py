import os
import shlex
import subprocess
import sys
from pathlib import Path
import yaml
import logging

log = logging.getLogger(__name__)

# load config
# Note: Path resolution adjusted for packages/core/src/jarvis_core/
ROOT = Path(__file__).resolve().parents[4]
CFG = ROOT / "configs" / "default.yml"
cfg = yaml.safe_load(CFG.read_text()) if CFG.exists() else {}

# allow env override
ENV_IDE_CLI = os.getenv("ANTIGRAVITY_CLI")
ENV_IDE_EXE = os.getenv("ANTIGRAVITY_EXE")
ENV_IDE_URL = os.getenv("ANTIGRAVITY_URL")

from jarvis_core.skills.links_bridge import LinksBridge
from jarvis_core.skills.recent_projects import RecentProjects
from jarvis_core.skills.tts_manager import TTSManager

class ActionExecutor:
    def __init__(self):
        self.links = LinksBridge()
        self.recent = RecentProjects()
        self.tts = TTSManager()

    def execute(self, cmd: dict):
        action = cmd.get("action", "noop")
        target = cmd.get("target")
        params = cmd.get("parameters", cmd.get("params", {}))
        say = cmd.get("say")

        if say:
            self.tts.speak(say)

        if action == "noop":
            return

        if action == "open_recent_project":
            project_path = params.get("project_path")
            if not project_path:
                top = self.recent.get_recent_projects()
                project_path = top[0] if top else None
            
            if project_path:
                ok, err = open_antigravity(project_path)
                if not ok:
                    self.tts.speak(f"Sir, I failed to open the project: {err}")
            else:
                self.tts.speak("Sir, I couldn't locate any recent projects to open.")

        elif action == "open_app":
            app = params.get("name", target or "")
            if app:
                try:
                    os.startfile(app)
                except Exception:
                    if "code" in app.lower() or "vscode" in app.lower():
                        subprocess.Popen(["code"], shell=True)
                    else:
                        log.error(f"Failed to start app: {app}")
                        self.tts.speak(f"Sir, I failed to launch {app}.")

        elif action == "run_command":
            command = params.get("command")
            if command:
                subprocess.Popen(command, shell=True)

        elif action == "speak":
            # Already handled by the 'say' block
            pass

        else:
            log.info(f"Action '{action}' not recognized by executor.")

def _run(cmd_list, cwd=None):
    try:
        log.info(f"Running: {cmd_list}")
        # use Popen without shell (safer)
        subprocess.Popen(cmd_list, cwd=cwd, shell=False)
        return True, None
    except Exception as e:
        log.exception("Executor run failed")
        return False, str(e)

def open_antigravity(project_path: str = None):
    """
    Open Antigravity IDE safely based on configuration or environment variables.
    Priority:
      1. Environment overrides (ANTIGRAVITY_EXE / ANTIGRAVITY_CLI / ANTIGRAVITY_URL)
      2. configs/default.yml: ide.exe_path, ide.cli_command, ide.open_url
    Returns: (ok: bool, err: Optional[str])
    """
    ide = cfg.get("ide", {}) if isinstance(cfg, dict) else {}
    exe = ENV_IDE_EXE or ide.get("exe_path") or ""
    cli = ENV_IDE_CLI or ide.get("cli_command") or ""
    url = ENV_IDE_URL or ide.get("open_url") or ""
    args = ide.get("open_args") or ""

    # sanitize input
    if project_path:
        p = Path(project_path)
        if not p.exists():
            return False, f"Project path not found: {project_path}"

    # prefer exe_path (absolute)
    if exe:
        cmd = [exe]
        if args:
            cmd += shlex.split(args)
        if project_path:
            cmd.append(str(project_path))
        return _run(cmd)

    # then cli command
    if cli:
        cmd = shlex.split(cli) if isinstance(cli, str) else [cli]
        if args:
            cmd += shlex.split(args)
        if project_path:
            cmd.append(str(project_path))
        return _run(cmd)

    # then open url in default browser
    if url:
        final = url
        if project_path:
            # append as query param if local web IDE supports it
            sep = "&" if "?" in url else "?"
            final = f"{url}{sep}open={shlex.quote(str(project_path))}"
        try:
            if sys.platform.startswith("win"):
                os.startfile(final)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", final])
            else:
                subprocess.Popen(["xdg-open", final])
            return True, None
        except Exception as e:
            log.exception("Failed to open URL")
            return False, str(e)

    return False, "No IDE launcher configured (set configs/default.yml or ANTIGRAVITY_* env vars)"
