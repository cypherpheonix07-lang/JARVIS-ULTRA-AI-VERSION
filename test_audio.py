import pyttsx3
import win32com.client

print("Testing Windows Text-to-Speech...")
print()

# Test 1: Try pyttsx3 (if available)
try:
    print("Test 1: pyttsx3 engine...")
    engine = pyttsx3.init()
    engine.say("Testing audio output")
    engine.runAndWait()
    print("✓ pyttsx3 worked!")
except Exception as e:
    print(f"✗ pyttsx3 failed: {e}")

print()

# Test 2: Try Windows SAPI
try:
    print("Test 2: Windows SAPI (win32com)...")
    speak = win32com.client.Dispatch("SAPI.SpVoice")
    speak.Speak("Testing Windows text to speech")
    print("✓ Windows SAPI worked!")
except Exception as e:
    print(f"✗ Windows SAPI failed: {e}")

print()
print("Audio test complete. Did you hear anything?")
input("Press Enter to exit...")
