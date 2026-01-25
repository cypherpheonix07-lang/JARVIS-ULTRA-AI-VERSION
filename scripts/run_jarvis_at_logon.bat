@echo off
cd /d "C:\Users\user\OneDrive\Desktop\CODING PROJECTS\PROJECT-JATAYAVU\JARVIS-ULTRA-AI-VERSION\packages\core\src"
"C:\Users\user\OneDrive\Desktop\CODING PROJECTS\PROJECT-JATAYAVU\JARVIS-ULTRA-AI-VERSION\.venv\Scripts\python.exe" -m uvicorn jarvis_core.server:app --host 127.0.0.1 --port 8000

