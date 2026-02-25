# JARVIS Test Guide

## Quick Test Options

### Option 1: Automated Test Script (Recommended)
Run the quick test script:
```powershell
.\test_jarvis.bat
```

### Option 2: Run Simple Demo
```powershell
venv\Scripts\activate
python main_simple_demo.py
```

### Option 3: Run Full JARVIS
```powershell
.\run_jarvis.bat
```

## Test Commands to Try

### Basic Greetings (Works without API key)
- "Hello"
- "How are you"
- "What can you do"

### Website Commands (Works without API key)
- "Open YouTube"
- "Open Google"
- "Open Instagram"
- "Open Wikipedia"
- "Search Google for artificial intelligence"

### System Commands (Works without API key)
- "What is the time"
- "Open app notepad"
- "Open app calculator"
- "System info"

### Exit Command
- "Jarvis quit"

## Expected Behavior

### When You Start JARVIS:
1. You'll hear: "Hello sir, I'm jarvis"
2. Console shows: "Say hey jarvis to start"
3. Say: **"Hey Jarvis"** to activate
4. Console shows: "Listening..."

### Voice Recognition Flow:
```
You: "Hey Jarvis"
JARVIS: "Listening enabled"
You: "Open YouTube"  
JARVIS: "Opening YouTube sir..."
[Browser opens YouTube]
```

### Demo Mode vs Full Mode

**Without API Key (Demo Mode):**
- ✓ Voice recognition works
- ✓ Website opening works
- ✓ Basic responses
- ✗ Limited AI chat (pre-defined responses)

**With API Key (Full Mode):**
- ✓ Everything in demo mode
- ✓ Full AI conversational chat
- ✓ Natural language understanding
- ✓ Context-aware responses

## Troubleshooting

### No Voice Output
- Check volume/speakers
- Ensure Windows Text-to-Speech is enabled
- Try: `Control Panel > Speech > Text to Speech`

### Microphone Not Working
- Check microphone permissions
- Windows Settings > Privacy > Microphone
- Ensure microphone is not muted

### Import Errors
- Make sure virtual environment is activated
- Run: `venv\Scripts\python -m pip install -r requirements.txt`

## Testing Checklist

- [ ] JARVIS starts and greets you
- [ ] Wake word "Hey Jarvis" activates listening
- [ ] Voice commands are recognized
- [ ] Websites open correctly
- [ ] Time command works
- [ ] JARVIS responds with voice
- [ ] "Jarvis quit" exits properly

## Next Steps After Testing

1. ✅ If everything works → You're ready to use JARVIS!
2. ⚙️ Add API key for full AI features
3. 🎹 Set up keyboard shortcut for easy access
4. 🚀 Enjoy your AI assistant!
