import subprocess
import sys
import shutil
from pathlib import Path

def open_vscode():
    try:
        print("🖥️ Opening VS Code")
        # Use --reuse-window to focus if already open
        if sys.platform.startswith("win"):
            subprocess.Popen(["code", "--reuse-window"], shell=True)
        else:
            subprocess.Popen(["code"])
        return True
    except Exception as e:
        print(f"Failed to open VS Code: {e}")
        return False

def open_intellij():
    print("🖥️ Opening IntelliJ")
    if sys.platform.startswith("win"):
        # Common paths for IntelliJ IDEA
        paths = [
            r"C:\Program Files\JetBrains\IntelliJ IDEA Community Edition\bin\ideal64.exe",
            r"C:\Program Files\JetBrains\IntelliJ IDEA Ultimate\bin\idea64.exe"
        ]
        for path in paths:
            if Path(path).exists():
                subprocess.Popen([path])
                return True
        print("IntelliJ executable not found in common locations.")
    else:
        # Assume 'idea' is in PATH for Linux/macOS
        if shutil.which("idea"):
            subprocess.Popen(["idea"])
            return True
    return False

def open_android_studio():
    print("🖥️ Opening Android Studio")
    if sys.platform.startswith("win"):
        path = r"C:\Program Files\Android\Android Studio\bin\studio64.exe"
        if Path(path).exists():
            subprocess.Popen([path])
            return True
        print("Android Studio not found.")
    else:
        if shutil.which("studio"):
            subprocess.Popen(["studio"])
            return True
    return False

def route_ide_command(text: str):
    text = text.lower()
    if "code" in text or "vs code" in text or "vscode" in text:
        return open_vscode()
    elif "android" in text or "studio" in text:
        return open_android_studio()
    elif "intellij" in text or "idea" in text:
        return open_intellij()
    return False
