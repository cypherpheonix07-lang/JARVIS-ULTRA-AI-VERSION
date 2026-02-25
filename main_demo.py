from vosk import Model, KaldiRecognizer
import pyaudio
import json
import webbrowser
import os
import datetime
from voice import gttsSpeak

# Demo responses without OpenAI API
demo_responses = {
    "hello": "Hello! I'm JARVIS in demo mode. I can help you open websites, play music, and tell time.",
    "how are you": "I'm doing great! This is a demo version without AI chat functionality.",
    "what can you do": "I can open websites like YouTube, Google, Wikipedia. I can also tell you the time and play music.",
    "default": "I'm in demo mode, so I can't use AI chat. But I can still help with basic commands!"
}
listening_enabled = False

def waitForWakeWord():
    try:
        from vosk import Model, KaldiRecognizer
        import pyaudio, json
        model = Model("./vosk/vosk-model-small-en-in-0.4")
        grammar = '["hey jarvis","jarvis","wake up","start listening"]'
        recognizer = KaldiRecognizer(model, 16000, grammar)
        mic = pyaudio.PyAudio()
        stream = mic.open(rate=16000, channels=1, format=pyaudio.paInt16, input=True, frames_per_buffer=8192)
        stream.start_stream()
        while True:
            data = stream.read(4096)
            if recognizer.AcceptWaveform(data):
                result = recognizer.Result()
                result_dict = json.loads(result)
                text = result_dict.get("text", "").strip()
                if text and ("hey jarvis" in text or text == "jarvis" or "wake up" in text or "start listening" in text):
                    stream.stop_stream()
                    stream.close()
                    mic.terminate()
                    return True
    except Exception:
        pass
    return False

def demo_chat(query):
    """Demo chat function that doesn't require OpenAI API"""
    query_lower = query.lower()
    
    # Check for keywords in the query
    for keyword, response in demo_responses.items():
        if keyword in query_lower:
            speak(response)
            return response
    
    # Default response
    speak(demo_responses["default"])
    return demo_responses["default"]

def takeCommand():
    mic = None
    stream = None
    try:
        model = Model("./vosk/vosk-model-small-en-in-0.4")
        recognizer = KaldiRecognizer(model, 16000)
        mic = pyaudio.PyAudio()
        stream = mic.open(rate=16000, channels=1, format=pyaudio.paInt16, input=True, frames_per_buffer=8192)
        stream.start_stream()

        print('Listening...')
        while True:
            data = stream.read(4096)
            if recognizer.AcceptWaveform(data):
                result = recognizer.Result()
                result_dict = json.loads(result)
                text = result_dict.get("text", "").strip()
                if text:
                    print(f"You said: {text}")
                    return text
    except Exception as e:
        print("Sorry could not recognize your voice!!!")
        speak('Sorry could not recognize your voice')
        return " "
    finally:
        if stream:
            stream.stop_stream()
            stream.close()
        if mic:
            mic.terminate()

def speak(query):
    gttsSpeak(query)

def handle_query(query):
    sites = [["youtube", "https://www.youtube.com/"],
             ["instagram", "https://www.instagram.com/"],
             ["facebook", "https://www.facebook.com/"],
             ["wikipedia", "https://www.wikipedia.org/"],
             ["google", "https://www.google.com/"]]
    for site in sites:
        if f"Open {site[0]}".lower() in query.lower():
            q = f"Opening {site[0]} sir..."
            webbrowser.open(site[1])
            speak(q)
            return
    if "open music" in query:
        musicPath = "Music\\raj.mp3"
        if os.path.exists(musicPath):
            q = f"Opening music"
            os.startfile(musicPath)
            speak(q)
        else:
            speak("Music file not found. Please check the Music folder.")
        return
    if "the time" in query:
        hour = datetime.datetime.now().strftime("%H")
        min = datetime.datetime.now().strftime("%M")
        sec = datetime.datetime.now().strftime("%S")
        speak(f"Sir, the time is {hour} hours, {min} minutes and {sec} seconds")
        return
    if "jarvis quit" in query.lower():
        speak("Goodbye Sir! Thank you for using JARVIS demo mode.")
        exit()
    demo_chat(query)

def run_real_time_vosk_demo():
    try:
        model = Model("./vosk/vosk-model-small-en-in-0.4")
        grammar = '["hey jarvis","jarvis","wake up","start listening"]'
        wake_recognizer = KaldiRecognizer(model, 16000, grammar)
        cmd_recognizer = KaldiRecognizer(model, 16000)
        mic = pyaudio.PyAudio()
        stream = mic.open(rate=16000, channels=1, format=pyaudio.paInt16, input=True, frames_per_buffer=8192)
        stream.start_stream()
        speak("Say hey jarvis to start")
        while True:
            data = stream.read(4096, exception_on_overflow=False)
            if not listening_enabled:
                if wake_recognizer.AcceptWaveform(data):
                    result = wake_recognizer.Result()
                    r = json.loads(result)
                    text = r.get("text", "")
                    if text and ("hey jarvis" in text or text == "jarvis" or "wake up" in text or "start listening" in text):
                        global listening_enabled
                        listening_enabled = True
                        speak("Listening enabled")
                continue
            else:
                if cmd_recognizer.AcceptWaveform(data):
                    result = cmd_recognizer.Result()
                    r = json.loads(result)
                    text = r.get("text", "").strip()
                    if not text:
                        continue
                    tl = text.lower()
                    if ("jarvis stop" in tl or "stop listening" in tl or "sleep" in tl):
                        listening_enabled = False
                        speak("Standing by")
                        continue
                    handle_query(text)
    except Exception:
        while True:
            q = input("You: ").strip()
            if q:
                handle_query(q)

print("=== JARVIS AI Assistant - Demo Mode ===")
print("This demo version works without OpenAI API key")
print("You can:")
print("- Open websites (YouTube, Google, Wikipedia, etc.)")
print("- Get current time")
print("- Play music")
print("- Basic voice interaction")
print("Say 'jarvis Quit' to exit")
print("=" * 50)

q = "Hello sir, I'm JARVIS in demo mode. No API key required!"
speak(q)
run_real_time_vosk_demo()
