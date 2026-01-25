# packages/windows_service/jarvis_service.py
import os
import sys
import time
import subprocess
import win32serviceutil
import win32service
import win32event
import servicemanager
from pathlib import Path

# Adjust paths
ROOT = Path(__file__).resolve().parents[2]  # repo root/packages/windows_service -> parents[1] is packages, parents[2] is root
# My logic:
# resolve(): c:\...\JARVIS-ULTRA-AI-VERSION\packages\windows_service\jarvis_service.py
# parents[0]: windows_service
# parents[1]: packages
# parents[2]: JARVIS-ULTRA-AI-VERSION
REPO_ROOT = Path(__file__).resolve().parents[2]
PYTHON_EXE = sys.executable  # path to python to run server.py or main.py
# We use server.py since that's our consolidated backend
JARVIS_MAIN = str(REPO_ROOT / "packages" / "core" / "src" / "jarvis_core" / "server.py")
LOG_DIR = REPO_ROOT / "data" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
STDOUT_LOG = str(LOG_DIR / "jarvis_service_stdout.log")
STDERR_LOG = str(LOG_DIR / "jarvis_service_stderr.log")

class JarvisService(win32serviceutil.ServiceFramework):
    _svc_name_ = "UltraJarvisService"
    _svc_display_name_ = "Ultra Jarvis Background Service"
    _svc_description_ = "Runs the UltraJarvis assistant in background (voice wake + actions)."

    def __init__(self, args):
        super().__init__(args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        self.process = None
        self.stop_requested = False

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        servicemanager.LogInfoMsg("UltraJarvisService - stop requested")
        self.stop_requested = True
        if self.process and self.process.poll() is None:
            try:
                self.process.terminate()
            except Exception:
                pass
        win32event.SetEvent(self.hWaitStop)

    def SvcDoRun(self):
        servicemanager.LogInfoMsg("UltraJarvisService - starting")
        self.main()

    def main(self):
        # Loop to keep the service alive and auto-restart the worker if it crashes
        while not self.stop_requested:
            try:
                # Start the main jarvis process
                # Using uvicorn to run the server
                with open(STDOUT_LOG, "ab") as out_f, open(STDERR_LOG, "ab") as err_f:
                    # uvicorn jarvis_core.server:app --host 127.0.0.1 --port 8000
                    self.process = subprocess.Popen(
                        [PYTHON_EXE, "-m", "uvicorn", "jarvis_core.server:app", "--host", "127.0.0.1", "--port", "8000"],
                        cwd=str(REPO_ROOT / "packages" / "core" / "src"),
                        stdout=out_f,
                        stderr=err_f,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                    )
                # Poll until the process exits or stop requested
                while self.process.poll() is None and not self.stop_requested:
                    time.sleep(1)
                # If process exited unexpectedly and no stop was requested, restart after delay
                if not self.stop_requested:
                    servicemanager.LogInfoMsg("UltraJarvisService - process ended, restarting in 3s")
                    time.sleep(3)
            except Exception as e:
                servicemanager.LogErrorMsg(f"UltraJarvisService error: {e}")
                time.sleep(5)
        servicemanager.LogInfoMsg("UltraJarvisService - stopped")

if __name__ == "__main__":
    # handle install/uninstall/start/stop via command line (requires admin)
    win32serviceutil.HandleCommandLine(JarvisService)
