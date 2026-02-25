import webbrowser
import os
import datetime
from vosk import Model, KaldiRecognizer
import pyaudio
import json

# Demo responses without OpenAI API
demo_responses = {
    "hello": "Hello! I'm JARVIS in simple demo mode. I can help you open websites and tell time.",
    "how are you": "I'm doing great! This is a demo version without AI chat functionality.",
    "what can you do": "I can open websites like YouTube, Google, Wikipedia. I can also tell you the time.",
    "help": "Available commands:\n- 'open youtube/google/wikipedia/facebook/instagram'\n- 'time' - get current time\n- 'quit' - exit\n- Type any text for demo chat",
    "default": "I'm in demo mode, so I can't use AI chat. But I can still help with basic commands! Type 'help' for available commands."
}
listening_enabled = False

def handle_query(query):
    ql = query.lower()
    sites = {
        "youtube": "https://www.youtube.com/",
        "instagram": "https://www.instagram.com/",
        "facebook": "https://www.facebook.com/",
        "wikipedia": "https://www.wikipedia.org/",
        "google": "https://www.google.com/"
    }
    for name, url in sites.items():
        if f"open {name}" in ql or name in ql:
            print(f"JARVIS: Opening {name.title()}...")
            webbrowser.open(url)
            return
    if "time" in ql:
        t = datetime.datetime.now()
        print(f"JARVIS: Sir, the time is {t.strftime('%H')}:{t.strftime('%M')}:{t.strftime('%S')}")
        return
    if "quit" in ql or "exit" in ql:
        print("JARVIS: Goodbye Sir! Thank you for using JARVIS simple voice demo.")
        exit()
    if "help" in ql:
        print("JARVIS: Available commands: open youtube/google/wikipedia/facebook/instagram, time, jarvis stop, jarvis quit")
        return
    r = demo_responses.get("default")
    print(f"JARVIS: {r}")

def run_real_time_vosk_simple():
    global listening_enabled
    model = Model("./vosk/vosk-model-small-en-in-0.4")
    wake_recognizer = KaldiRecognizer(model, 16000, '["hey jarvis","jarvis","wake up","start listening"]')
    cmd_recognizer = KaldiRecognizer(model, 16000)
    mic = pyaudio.PyAudio()
    stream = mic.open(rate=16000, channels=1, format=pyaudio.paInt16, input=True, frames_per_buffer=8192)
    stream.start_stream()
    print("JARVIS: Say 'hey jarvis' to start")
    while True:
        data = stream.read(4096, exception_on_overflow=False)
        if not listening_enabled:
            if wake_recognizer.AcceptWaveform(data):
                r = json.loads(wake_recognizer.Result())
                text = r.get("text", "")
                if text and ("hey jarvis" in text or text == "jarvis" or "wake up" in text or "start listening" in text):
                    listening_enabled = True
                    print("JARVIS: Listening enabled")
            continue
        else:
            if cmd_recognizer.AcceptWaveform(data):
                r = json.loads(cmd_recognizer.Result())
                text = r.get("text", "").strip()
                if not text:
                    continue
                tl = text.lower()
                if ("jarvis stop" in tl or "stop listening" in tl or "sleep" in tl):
                    listening_enabled = False
                    print("JARVIS: Standing by")
                    continue
                handle_query(text)

def demo_chat(query):
    """Demo chat function that doesn't require OpenAI API"""
    query_lower = query.lower()
    
    # Check for keywords in the query
    for keyword, response in demo_responses.items():
        if keyword in query_lower:
            print(f"JARVIS: {response}")
            return response
    
    # Default response
    print(f"JARVIS: {demo_responses['default']}")
    return demo_responses["default"]

def get_user_input():
    """Get text input from user"""
    try:
        text = input("You: ").strip()
        return text
    except KeyboardInterrupt:
        return "quit"
    except:
        return ""

print("=" * 60)
print("=== JARVIS AI Assistant - Simple Voice Demo ===")
print("Works without OpenAI API key; uses microphone with Vosk")
print("")
print("Available commands:")
print("- 'open youtube/google/wikipedia/facebook/instagram'")
print("- 'time' - get current time")
print("- 'help' - show this help")
print("- 'quit' - exit")
print("- Type anything else for demo chat responses")
print("=" * 60)

print("JARVIS: Hello sir, I'm JARVIS in simple voice demo. No API key required!")
run_real_time_vosk_simple()
