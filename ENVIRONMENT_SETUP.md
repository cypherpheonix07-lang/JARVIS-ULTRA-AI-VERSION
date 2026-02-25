# Environment Setup - Please Configure

## OpenAI API Key (Required for Full AI Features)

To enable full AI chat capabilities, you need to add your OpenAI API key.

### Option 1: Set Environment Variable (Recommended)
```powershell
# Add to your system environment variables
[System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'sk-your-key-here', 'User')
```

### Option 2: Edit config.py
Open `config.py` and replace the API key:
```python
import os
apikey = "sk-your-actual-api-key-here"
```

## Without API Key
JARVIS will still work in demo mode with:
- ✓ Voice recognition
- ✓ Website opening commands
- ✓ System commands
- ✓ Local AI (limited)
- ✗ Full AI chat (disabled)

## Get an API Key
1. Visit https://platform.openai.com/
2. Sign up or log in
3. Go to API Keys section
4. Create a new API key
5. Copy and paste it using one of the options above
