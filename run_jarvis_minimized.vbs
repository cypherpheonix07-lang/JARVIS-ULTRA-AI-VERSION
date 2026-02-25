' JARVIS AI Assistant - Minimized Window Launcher
' This VBScript runs JARVIS in a minimized window

Set WshShell = CreateObject("WScript.Shell")
Set FSO = CreateObject("Scripting.FileSystemObject")

' Get the script directory
ScriptDir = FSO.GetParentFolderName(WScript.ScriptFullName)

' Change to the script directory
WshShell.CurrentDirectory = ScriptDir

' Check for virtual environment in parent directory
ParentDir = FSO.GetParentFolderName(ScriptDir)
If FSO.FolderExists(ParentDir & "\.venv\Scripts") Then
    ' Activate virtual environment and run
    WshShell.Run "cmd /c """ & ParentDir & "\.venv\Scripts\activate.bat && cd /d """ & ScriptDir & """ && python main.py""", 7, False
Else
    ' Run without virtual environment
    WshShell.Run "cmd /c cd /d """ & ScriptDir & """ && python main.py", 7, False
End If

' 7 = Minimized window, False = Don't wait for completion

Set WshShell = Nothing

