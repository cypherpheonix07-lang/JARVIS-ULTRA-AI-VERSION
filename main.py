
import speech_recognition as sr
import webbrowser
import os
import datetime
import openai
from config import apikey
from voice import winSpeak, gttsSpeak, record_audio, mfccVector, load_wav_mono
import importlib
import threading
import urllib.parse
import fnmatch
from pathlib import Path
import numpy as np
import time
import shutil
import platform
import subprocess
import socket

HAS_TRANSFORMERS = False
try:
    HAS_TRANSFORMERS = importlib.util.find_spec("transformers") is not None
except Exception:
    HAS_TRANSFORMERS = False

local_ai_components = {"tokenizer": None, "model": None}


# Initialize chatStr variable
chatStr = ""
chat_history = []
current_language = "en"
admin_voice_enabled = False
admin_voice_profile = None
admin_auth_expires_at = 0
listening_enabled = False

# Function to generate chat-based response using OpenAI API
def ai(query):
    if has_api_key():
        openai.api_key = apikey
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are JARVIS, a helpful voice assistant."},
                    {"role": "user", "content": query}
                ],
                temperature=0.7,
                max_tokens=256,
                top_p=1,
                frequency_penalty=0,
                presence_penalty=0
            )
            content = response["choices"][0]["message"]["content"].strip()
            speak(content)
            return content
        except Exception:
            pass
    if HAS_TRANSFORMERS:
        try:
            return local_ai_stream(query)
        except Exception:
            pass
    return demo_chat(query)


def chat(query):
    global chat_history
    chat_history.append({"role": "user", "content": query})
    if has_api_key():
        openai.api_key = apikey
        base = [{"role": "system", "content": "You are JARVIS, a helpful voice assistant."}]
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=base + chat_history,
                temperature=0.7,
                max_tokens=256,
                top_p=1,
                frequency_penalty=0,
                presence_penalty=0
            )
            content = response["choices"][0]["message"]["content"].strip()
            chat_history.append({"role": "assistant", "content": content})
            speak(content)
            return content
        except Exception:
            pass
    if HAS_TRANSFORMERS:
        try:
            content = local_ai_stream(query)
            chat_history.append({"role": "assistant", "content": content})
            return content
        except Exception:
            pass
    return demo_chat(query)


def takeCommand():
    ans = sr.Recognizer()
    with sr.Microphone() as source:
        print('Listening...')
        ans.pause_threshold = 0.5
        audio = ans.listen(source)

        try:
            print("Recognizing...")
            lang_code = "hi-IN" if current_language.startswith("hi") else "en-in"
            text = ans.recognize_google(audio, language=lang_code)

        except Exception as e:
            print("Sorry could not recognize your voice!!!")
            speak('Sorry could not recognize your voice')
            try:
                typed = input("Type your command: ").strip()
                return typed if typed else " "
            except Exception:
                return " "
        return text

def takeCommandVosk():
    try:
        from vosk import Model, KaldiRecognizer
        import pyaudio, json
        model_path = "./vosk/vosk-model-small-hi-0.22" if current_language.startswith("hi") else "./vosk/vosk-model-small-en-in-0.4"
        if os.path.exists(model_path):
            model = Model(model_path)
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
                        stream.stop_stream()
                        stream.close()
                        mic.terminate()
                        return text
    except Exception:
        pass
    return takeCommand()

def waitForWakeWord():
    try:
        from vosk import Model, KaldiRecognizer
        import pyaudio, json
        model_path = "./vosk/vosk-model-small-hi-0.22" if current_language.startswith("hi") else "./vosk/vosk-model-small-en-in-0.4"
        if os.path.exists(model_path):
            model = Model(model_path)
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

def speak(query):
    if current_language.startswith("hi"):
        gttsSpeak(query)
    else:
        winSpeak(query)

def setLanguage(lang):
    global current_language
    l = lang.lower()
    if l in ["en", "english", "en-in", "en-us"]:
        current_language = "en"
        speak("Language set to English")
    elif l in ["hi", "hindi", "hi-in"]:
        current_language = "hi"
        speak("Language set to Hindi")

def demo_chat(query):
    demo_responses = {
        "hello": "Hello! I'm JARVIS. Basic features are available.",
        "how are you": "I'm operating in demo mode without AI cloud access.",
        "what can you do": "I can open websites, play music, and tell you the time.",
        "default": "AI chat is in demo mode. Please set the OpenAI API key to enable full AI."
    }
    q = query.lower()
    for k, v in demo_responses.items():
        if k in q:
            speak(v)
            return v
    speak(demo_responses["default"])
    return demo_responses["default"]

def has_api_key():
    k = apikey or ""
    return bool(k) and ("YOUR_OPENAI_API_KEY_HERE" not in k) and ("demo" not in k)

def local_ai_stream(query):
    from transformers import AutoTokenizer, AutoModelForCausalLM, TextIteratorStreamer
    if local_ai_components["tokenizer"] is None:
        local_ai_components["tokenizer"] = AutoTokenizer.from_pretrained("distilgpt2")
        local_ai_components["model"] = AutoModelForCausalLM.from_pretrained("distilgpt2")
    tok = local_ai_components["tokenizer"]
    model = local_ai_components["model"]
    inputs = tok(query, return_tensors="pt")
    streamer = TextIteratorStreamer(tok, skip_prompt=True, skip_special_tokens=True)
    t = threading.Thread(target=model.generate, kwargs={"inputs": inputs["input_ids"], "max_length": inputs["input_ids"].shape[1]+128, "do_sample": True, "temperature": 0.9, "top_p": 0.95, "streamer": streamer})
    t.start()
    out_text = ""
    buf = ""
    for token in streamer:
        buf += token
        out_text += token
        if any(p in buf for p in [".", "?", "!"]) or len(buf) > 80:
            speak(buf.strip())
            buf = ""
    if buf.strip():
        speak(buf.strip())
    return out_text.strip()
    
def security_dir():
    d = os.path.join(os.path.dirname(__file__), "security")
    if not os.path.exists(d):
        os.makedirs(d, exist_ok=True)
    return d

def admin_uploads_dir():
    d = os.path.join(security_dir(), "uploads")
    if not os.path.exists(d):
        os.makedirs(d, exist_ok=True)
    return d

def load_admin_profile():
    global admin_voice_profile
    try:
        p = os.path.join(security_dir(), "admin_voice.npz")
        if os.path.exists(p):
            data = np.load(p)
            admin_voice_profile = data["vec"]
    except Exception:
        admin_voice_profile = None

def save_admin_profile(vec):
    try:
        p = os.path.join(security_dir(), "admin_voice.npz")
        np.savez(p, vec=vec)
        return True
    except Exception:
        return False

def enroll_admin_voice():
    global admin_voice_enabled, admin_voice_profile
    a = record_audio(seconds=4, rate=16000)
    v = mfccVector(a, 16000)
    if save_admin_profile(v):
        admin_voice_profile = v
        admin_voice_enabled = True
        speak("Admin voice enrolled")
    else:
        speak("Enrollment failed")

def authorize_admin_voice():
    global admin_auth_expires_at
    load_admin_profile()
    if admin_voice_profile is None:
        speak("No admin voice enrolled")
        return False
    speak("Authorize admin now")
    a = record_audio(seconds=3, rate=16000)
    v = mfccVector(a, 16000)
    sim = float(np.dot(v, admin_voice_profile))
    if sim >= 0.85:
        admin_auth_expires_at = time.time() + 600
        speak("Admin authorized")
        return True
    speak("Authorization failed")
    return False

def is_admin_authorized():
    return admin_voice_enabled and time.time() < admin_auth_expires_at

def require_admin():
    if is_admin_authorized():
        return True
    return authorize_admin_voice()

def resolve_path(p):
    if not p:
        return ""
    s = p.strip().strip('"').strip("'")
    return os.path.expanduser(os.path.expandvars(s))

def list_folder(path):
    try:
        up = path.upper()
        if up.startswith("C\\WINDOWS") or up.startswith("C:\\PROGRAM FILES"):
            if not require_admin():
                speak("Admin required")
                return
        entries = os.listdir(path)
        for e in entries[:50]:
            print(e)
        speak(f"{len(entries)} items")
    except Exception:
        speak("Unable to list folder")

def read_file(path):
    try:
        if not os.path.isfile(path):
            speak("File not found")
            return
        up = path.upper()
        if up.startswith("C\\WINDOWS") or up.startswith("C:\\PROGRAM FILES"):
            if not require_admin():
                speak("Admin required")
                return
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read(2000)
        print(content)
        speak("Read file")
    except Exception:
        speak("Unable to read file")

def search_files(term, root):
    results = []
    t = term
    try:
        if root.upper().startswith("C\\") and not str(Path.home()).upper().startswith(root.upper()):
            if not require_admin():
                speak("Admin required")
                return results
        for dirpath, dirnames, filenames in os.walk(root):
            for name in filenames:
                if fnmatch.fnmatch(name.lower(), f"*{t.lower()}*"):
                    results.append(os.path.join(dirpath, name))
                    if len(results) >= 200:
                        return results
    except Exception:
        pass
    return results

def handle_query(query):
    global admin_voice_enabled
    sites = [["youtube", "https://www.youtube.com/"], ["instagram", "https://www.instagram.com/"],
             ["facebook", "https://www.facebook.com/"],
             ["wikipedia", "https://www.wikipedia.org/"], ["google", "https://www.google.com/"],
             ["twitter", "https://twitter.com/"], ["reddit", "https://www.reddit.com/"],
             ["stackoverflow", "https://stackoverflow.com/"], ["github", "https://github.com/"],
             ["gmail", "https://mail.google.com/"], ["whatsapp", "https://web.whatsapp.com/"]]

    for site in sites:
        if f"Open {site[0]}".lower() in query.lower():
            q = f"Opening {site[0]} sir..."
            webbrowser.open(site[1])
            speak(q)
            return

    if "open music" in query:
        musicPath = "Music\\raj.mp3"
        q = f"Opening music"
        os.startfile(musicPath)
        speak(q)
        return

    if "using artificial intelligence" in query.lower():
        ai(query)
        return

    if "input query" in query.lower():
        q = input("Enter any query: ")
        speak(f"Sir, Your query is {q}")
        ai(q)
        return

    if "the time" in query:
        hour = datetime.datetime.now().strftime("%H")
        min = datetime.datetime.now().strftime("%M")
        sec = datetime.datetime.now().strftime("%S")
        speak(f"Sir Time is {hour} bus ke {min} minutes or {sec} second")
        return

    if "jarvis quit" in query.lower():
        speak("Okay Sir")
        exit()

    if "switch to hindi" in query.lower() or "language hindi" in query.lower():
        setLanguage("hi")
        return

    if "switch to english" in query.lower() or "language english" in query.lower():
        setLanguage("en")
        return

    if "search google for" in query.lower():
        term = query.lower().split("search google for", 1)[1].strip()
        url = "https://www.google.com/search?q=" + urllib.parse.quote(term)
        webbrowser.open(url)
        speak("Searching Google")
        return

    if "search wikipedia for" in query.lower():
        term = query.lower().split("search wikipedia for", 1)[1].strip()
        url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(term.replace(" ", "_"))
        webbrowser.open(url)
        speak("Opening Wikipedia")
        return

    if "admin uploads folder" in query.lower():
        os.startfile(admin_uploads_dir())
        speak("Opening admin uploads folder")
        return

    if "admin voice upload from file" in query.lower():
        arg = query.split("admin voice upload from file", 1)[1].strip()
        p = resolve_path(arg)
        try:
            audio = load_wav_mono(p, 16000)
            v = mfccVector(audio, 16000)
            if save_admin_profile(v):
                load_admin_profile()
                admin_voice_enabled = True
                speak("Admin voice uploaded and enabled")
            else:
                speak("Upload failed")
        except Exception:
            speak("Unable to process file")
        return

    if "set admin voice from latest upload" in query.lower():
        try:
            folder = admin_uploads_dir()
            files = sorted([os.path.join(folder, f) for f in os.listdir(folder)], key=lambda x: os.path.getmtime(x), reverse=True)
            if files:
                audio = load_wav_mono(files[0], 16000)
                v = mfccVector(audio, 16000)
                if save_admin_profile(v):
                    load_admin_profile()
                    admin_voice_enabled = True
                    speak("Admin voice set from latest upload")
                else:
                    speak("Set failed")
            else:
                speak("No uploads found")
        except Exception:
            speak("Unable to set from upload")
        return

    if "enroll admin voice" in query.lower():
        enroll_admin_voice()
        return

    if "enable admin voice" in query.lower():
        load_admin_profile()
        if admin_voice_profile is not None:
            admin_voice_enabled = True
            speak("Admin voice enabled")
        else:
            speak("No admin voice enrolled")
        return

    if "disable admin voice" in query.lower():
        admin_voice_enabled = False
        speak("Admin voice disabled")
        return

    if "authorize admin" in query.lower():
        authorize_admin_voice()
        return

    if "list folder" in query.lower():
        arg = query.split("list folder", 1)[1].strip()
        path = resolve_path(arg) if arg else str(Path.home())
        list_folder(path)
        return

    if "open folder" in query.lower():
        arg = query.split("open folder", 1)[1].strip()
        path = resolve_path(arg)
        if os.path.isdir(path):
            os.startfile(path)
            speak("Opening folder")
        else:
            speak("Folder not found")
        return

    if "read file" in query.lower():
        arg = query.split("read file", 1)[1].strip()
        path = resolve_path(arg)
        read_file(path)
        return

    if "open file" in query.lower():
        arg = query.split("open file", 1)[1].strip()
        path = resolve_path(arg)
        if os.path.isfile(path):
            os.startfile(path)
            speak("Opening file")
        else:
            speak("File not found")
        return

    if "search files for" in query.lower():
        arg = query.lower().split("search files for", 1)[1].strip()
        res = search_files(arg, str(Path.home()))
        speak(f"Found {len(res)} results")
        for p in res[:5]:
            print(p)
        return

    if "search system for" in query.lower():
        arg = query.lower().split("search system for", 1)[1].strip()
        res = search_files(arg, "C:\\")
        speak(f"Found {len(res)} results")
        for p in res[:5]:
            print(p)
        return

    if "list drives" in query.lower():
        list_drives()
        return

    if "disk space" in query.lower():
        try:
            d = query.lower().split("disk space", 1)[1].strip().strip(":")
            d = d[:1].upper()
            disk_space(d)
        except Exception:
            speak("Specify drive letter")
        return

    if "open app" in query.lower():
        name = query.split("open app", 1)[1].strip()
        open_app(name)
        return

    if "show env" in query.lower() or "environment variables" in query.lower():
        show_env_vars()
        return

    if "system info" in query.lower():
        system_info()
        return

    if "network info" in query.lower() or "ip address" in query.lower():
        network_info()
        return

    if "list users" in query.lower():
        list_users()
        return

    if "list processes" in query.lower() or "process list" in query.lower():
        list_processes()
        return

    if "write file" in query.lower() and " with " in query.lower():
        parts = query.split("write file", 1)[1]
        pth, txt = parts.split(" with ", 1)
        path = resolve_path(pth.strip())
        write_file(path, txt)
        return

    if "copy file" in query.lower() and " to " in query.lower():
        parts = query.split("copy file", 1)[1]
        src, dst = parts.split(" to ", 1)
        copy_file(resolve_path(src.strip()), resolve_path(dst.strip()))
        return

    if "move file" in query.lower() and " to " in query.lower():
        parts = query.split("move file", 1)[1]
        src, dst = parts.split(" to ", 1)
        move_file(resolve_path(src.strip()), resolve_path(dst.strip()))
        return

    if "delete file" in query.lower():
        p = query.split("delete file", 1)[1].strip()
        delete_file(resolve_path(p))
        return

    chat(query)

def list_drives():
    drives = []
    for c in range(ord('A'), ord('Z')+1):
        d = chr(c) + ":\\"
        if os.path.exists(d):
            drives.append(d)
    for d in drives:
        print(d)
    speak(f"{len(drives)} drives")

def disk_space(drive):
    try:
        du = shutil.disk_usage(drive+":\\")
        total = du.total // (1024*1024*1024)
        used = du.used // (1024*1024*1024)
        free = du.free // (1024*1024*1024)
        print(f"Total: {total} GB, Used: {used} GB, Free: {free} GB")
        speak("Disk info")
    except Exception:
        speak("Unable to get disk info")

def open_app(name):
    apps = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "paint": "mspaint.exe",
        "cmd": "cmd.exe",
        "powershell": "powershell.exe",
        "explorer": "explorer.exe",
        "task manager": "taskmgr.exe"
    }
    k = name.strip().lower()
    if k in apps:
        try:
            subprocess.Popen(apps[k])
            speak("Opening app")
        except Exception:
            speak("Unable to open app")
    else:
        speak("App not found")

def is_protected_path(path):
    up = path.upper()
    return up.startswith("C\\WINDOWS") or up.startswith("C:\\PROGRAM FILES")

def write_file(path, text):
    try:
        if is_protected_path(path):
            if not require_admin():
                speak("Admin required")
                return
        with open(path, "w", encoding="utf-8", errors="ignore") as f:
            f.write(text)
        speak("File written")
    except Exception:
        speak("Unable to write file")

def copy_file(src, dst):
    try:
        if is_protected_path(dst) or is_protected_path(src):
            if not require_admin():
                speak("Admin required")
                return
        shutil.copy2(src, dst)
        speak("File copied")
    except Exception:
        speak("Unable to copy file")

def move_file(src, dst):
    try:
        if is_protected_path(dst) or is_protected_path(src):
            if not require_admin():
                speak("Admin required")
                return
        shutil.move(src, dst)
        speak("File moved")
    except Exception:
        speak("Unable to move file")

def delete_file(path):
    try:
        if is_protected_path(path):
            if not require_admin():
                speak("Admin required")
                return
        if os.path.isfile(path):
            os.remove(path)
            speak("File deleted")
        else:
            speak("File not found")
    except Exception:
        speak("Unable to delete file")

def show_env_vars():
    try:
        items = list(os.environ.items())
        for k, v in items[:50]:
            print(f"{k}={v}")
        speak(f"{len(items)} env vars")
    except Exception:
        speak("Unable to read environment")

def system_info():
    try:
        info = f"{platform.system()} {platform.release()} {platform.version()}"
        print(info)
        speak("System info")
    except Exception:
        speak("Unable to get system info")

def network_info():
    try:
        h = socket.gethostname()
        ip = socket.gethostbyname(h)
        print(f"Hostname: {h}\nIP: {ip}")
        out = subprocess.check_output(["ipconfig"], shell=True, encoding="utf-8", errors="ignore")
        print(out[:2000])
        speak("Network info")
    except Exception:
        speak("Unable to get network info")

def list_users():
    try:
        out = subprocess.check_output(["cmd", "/c", "net", "user"], encoding="utf-8", errors="ignore")
        print(out)
        speak("Users listed")
    except Exception:
        speak("Unable to list users")

def list_processes():
    try:
        out = subprocess.check_output(["tasklist"], encoding="utf-8", errors="ignore")
        print(out[:2000])
        speak("Processes listed")
    except Exception:
        speak("Unable to list processes")

def run_real_time_vosk():
    global listening_enabled
    try:
        from vosk import Model, KaldiRecognizer
        import pyaudio, json
        model_path = "./vosk/vosk-model-small-hi-0.22" if current_language.startswith("hi") else "./vosk/vosk-model-small-en-in-0.4"
        if not os.path.exists(model_path):
            while True:
                q = takeCommand()
                if q:
                    handle_query(q)
            return
        model = Model(model_path)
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
            q = takeCommand()
            if q:
                handle_query(q)

if __name__ == "__main__":
    q = "Hello sir, I'm jarvis."
    speak(q)
    run_real_time_vosk()
