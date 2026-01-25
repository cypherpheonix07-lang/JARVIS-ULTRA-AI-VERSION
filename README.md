# Ultra-Jarvis: Hyper-Advanced Personal AI (J.A.R.V.I.S. Mode)

A local-first, cinematic AI assistant running on your Windows environment. 

## 🦾 Mission Parameters
- **Identity**: Just A Rather Very Intelligent System (J.A.R.V.I.S.).
- **Wake Protocol**: 
  - `Clap (Single)` -> Silent System Initialization (HUD Flicker).
  - `Wake Phrase ("Daddy's home")` -> Automated State Restoration & Greeting.
- **Operational Alignment**: Brief, eloquent, witty, and proactive. Zero "as an AI" disclaimers.

## 🚀 Quick Start (Deployment)

### 1. Repository Setup
```bash
git clone git@github.com:your-username/ultrajarvis.git
cd ultrajarvis
```

### 2. Physical & logical Bootstrap
```bash
# Install dependencies & activate venv
powershell -ExecutionPolicy Bypass -File .\scripts\install_and_test_all.ps1
```

### 3. Model Acquisition
> [!IMPORTANT]
> Large models are not tracked in Git.
```bash
# Run the installer to fetch LLM and ASR binaries
# (Assuming scripts/install_models.sh or similar exists)
bash scripts/install_models.sh 
```

### 4. Atmospheric Initiation
```powershell
# Launch full cinematic stack
powershell -ExecutionPolicy Bypass -File .\scripts\start_all_windows.ps1
```

## 🛠️ Tech Stack
- **Orchestration**: Python 3.10+ (FastAPI + Asyncio)
- **Signal Logic**: Rust (CPAL) + MFCC Template Matching
- **UI Architecture**: Electron + React/Vite (IronHUD)
- **ASR/TTS**: Whisper.cpp (Local) & pyttsx3

## 📦 Repository Structure
- `packages/core`: J.A.R.V.I.S. brain and hardware drivers.
- `packages/ui`: Cinematic HUD and dashboard.
- `integrations/links_mark2`: Bridging scripts for the LINKS community ecosystem.
- `configs`: YAML/ENV settings (ignored).

---
*Verified within Project Jatayavu parameters.*
