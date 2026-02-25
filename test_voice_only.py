"""Simple JARVIS Test - Just Voice Output"""
import sys
import os

# Add parent directory to path to import voice module
sys.path.insert(0, os.path.dirname(__file__))

print("Testing JARVIS voice output...")
print()

try:
    from voice import winSpeak, gttsSpeak
    
    print("Test 1: Windows SAPI (winSpeak)...")
    winSpeak("Hello sir, I'm jarvis. This is a test.")
    print("✓ winSpeak completed")
    print()
    
    print("Test 2: Google TTS (gttsSpeak)...")
    gttsSpeak("This is Google text to speech test.")
    print("✓ gttsSpeak completed")
    print()
    
    print("Voice test complete!")
    print("Did you hear both voice outputs?")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

input("\nPress Enter to exit...")
