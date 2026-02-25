# Enable Full AI Mode - Step-by-Step Guide

## What Changes When You Enable Full AI?

### Demo Mode (Current) 🔸
- Basic voice commands
- Website opening
- Pre-defined responses
- Limited conversation

### Full AI Mode (After Setup) ✨
- **Natural conversations** with GPT-3.5 Turbo
- **Context awareness** - remembers conversation
- **Intelligent responses** to any question
- **Problem solving** capabilities
- All demo features PLUS full AI chat

---

## Step 1: Get Your OpenAI API Key

### Option A: Quick Link
🔗 **Go to**: https://platform.openai.com/api-keys

### Option B: Manual Process
1. Visit https://platform.openai.com/
2. Sign up or log in with your account
3. Navigate to **API Keys** section
4. Click **"Create new secret key"**
5. Give it a name (e.g., "JARVIS")
6. **Copy the key** - it starts with `sk-`
7. ⚠️ **Save it immediately** - you won't see it again!

### Pricing (As of 2024)
- **GPT-3.5 Turbo**: ~$0.002 per 1K tokens (very affordable)
- **Free credits** often available for new accounts
- You can set spending limits

---

## Step 2: Configure the API Key

### Method 1: PowerShell Command (Recommended)

Run this PowerShell command (replace `YOUR_API_KEY_HERE` with your actual key):

```powershell
# Replace sk-your-actual-key-here with your real API key
$apiKey = "sk-your-actual-key-here"
$configPath = "c:\Users\user\Downloads\JARVIS-AI-Assistant-Main\JARVIS-AI-Assistant-main\config.py"
"import os`napikey = `"$apiKey`"`n" | Set-Content -Path $configPath
Write-Host "✓ API key configured successfully!" -ForegroundColor Green
```

### Method 2: Manual Edit

1. Open [`config.py`](file:///c:/Users/user/Downloads/JARVIS-AI-Assistant-Main/JARVIS-AI-Assistant-main/config.py)
2. Replace the entire file with:
```python
import os
apikey = "sk-your-actual-api-key-here"
```
3. Save the file

### Method 3: Environment Variable (Most Secure)

```powershell
# Set system environment variable
[System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'sk-your-key-here', 'User')
# Restart terminal after this
```

---

## Step 3: Test Full AI Mode

### Option 1: Run Full Version
```powershell
.\run_jarvis.bat
```

### Option 2: Test Specific AI Feature
```powershell
venv\Scripts\activate
python -c "from config import apikey; print('API Key:', apikey[:10] + '...' if apikey and 'sk-' in apikey else 'NOT SET')"
```

---

## Step 4: Verify AI is Working

Once started, try these AI-powered commands:

1. Say: **"Hey Jarvis"**
2. Say: **"Tell me about quantum computing"**
3. JARVIS should give an intelligent, detailed response

### Test Questions:
- "Explain artificial intelligence in simple terms"
- "Write a short poem about technology"
- "What's the weather like?" (will use AI to respond)
- "Help me brainstorm ideas for a birthday party"

---

## Troubleshooting

### Error: "No API key found"
- Check `config.py` has your key
- Make sure it starts with `sk-`
- No quotes or extra spaces

### Error: "Invalid API key"
- Verify the key is correct
- Check it's not expired
- Try creating a new key

### Error: "Rate limit exceeded"
- You've hit usage limits
- Wait a few minutes
- Check your OpenAI account billing

### AI Still Gives Demo Responses
- Restart JARVIS completely
- Check `config.py` was saved
- Verify key doesn't contain 'demo' or 'YOUR_OPENAI'

---

## Security Best Practices

⚠️ **IMPORTANT:**
- **Never share** your API key
- **Never commit** it to Git
- **Don't post** it publicly
- **Rotate keys** regularly

---

## Ready to Enable?

Choose your preferred method above and follow the steps. Once your API key is configured, restart JARVIS and enjoy full AI capabilities! 🚀
