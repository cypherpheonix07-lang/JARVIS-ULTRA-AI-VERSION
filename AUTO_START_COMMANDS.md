# Auto-Start JARVIS on Login - Command Guide

## Quick Setup (Choose One Method)

### Method 1: Run the Automated Script (Easiest)
Simply run this script which will handle everything:
```powershell
.\setup_startup.bat
```

### Method 2: PowerShell One-Liner
Copy and paste this command in PowerShell:
```powershell
$WshShell = New-Object -ComObject WScript.Shell; $Startup = $WshShell.SpecialFolders('Startup'); $Shortcut = $WshShell.CreateShortcut($Startup + '\JARVIS AI Assistant.lnk'); $Shortcut.TargetPath = 'c:\Users\user\Downloads\JARVIS-AI-Assistant-Main\JARVIS-AI-Assistant-main\run_jarvis.bat'; $Shortcut.WorkingDirectory = 'c:\Users\user\Downloads\JARVIS-AI-Assistant-Main\JARVIS-AI-Assistant-main'; $Shortcut.WindowStyle = 7; $Shortcut.Save(); Write-Host "JARVIS added to startup!" -ForegroundColor Green
```

### Method 3: Manual Setup
1. Press `Win + R`
2. Type: `shell:startup` and press Enter
3. Copy the "JARVIS AI Assistant" shortcut from your Desktop
4. Paste it into the Startup folder that opened

## What Happens After Setup

- JARVIS will automatically start when you log in to Windows
- It will run minimized in the background
- You'll hear "Hello sir, I'm jarvis" when it starts
- Say "Hey Jarvis" to activate it anytime

## To Remove Auto-Start

### Option 1: Command
```powershell
Remove-Item "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\JARVIS AI Assistant.lnk" -ErrorAction SilentlyContinue; Write-Host "JARVIS removed from startup" -ForegroundColor Yellow
```

### Option 2: Manual
1. Press `Win + R`
2. Type: `shell:startup`
3. Delete the "JARVIS AI Assistant" shortcut

## Verify Auto-Start is Enabled

Check if JARVIS is in startup:
```powershell
Get-ChildItem "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup" | Where-Object {$_.Name -like "*JARVIS*"}
```
