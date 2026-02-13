# 🔐 Environment Variables Setup Guide

## ✅ What I've Done

I've updated your `config.py` to use environment variables from a `.env` file for better security!

---

## 📝 Steps to Complete Setup

### 1. Create `.env` File

Navigate to the `WhatsappSupportChatbot` folder and create a file named `.env`:

```bash
cd WhatsappSupportChatbot
```

Create a new file called `.env` and add:

```bash
# API Keys
GROQ_API_KEY=your_groq_api_key_here
DEEPGRAM_API_KEY=your_deepgram_api_key_here

# Optional: Customize port
# SOCKET_PORT=5050
```

### 2. Create `.env.example` (Template for Others)

Create another file called `.env.example` as a template:

```bash
# API Keys - Replace with your actual keys
GROQ_API_KEY=your_groq_api_key_here
DEEPGRAM_API_KEY=your_deepgram_api_key_here

# Optional: Customize port
# SOCKET_PORT=5050
```

---

## 🎯 What Changed in `config.py`

### Before:
```python
GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # Set in .env
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")  # Set in .env
```

### After:
```python
from dotenv import load_dotenv
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

# Validates keys exist
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")
```

---

## ✅ Benefits

1. **🔒 Security**: API keys no longer in source code
2. **🚫 Git Safe**: `.env` is in `.gitignore` (won't be committed)
3. **✨ Clean**: Easy to manage different environments
4. **📋 Template**: `.env.example` shows what's needed

---

## 🚀 Quick Setup Commands

### Windows (PowerShell):
```powershell
cd WhatsappSupportChatbot

# Create .env file
@"
GROQ_API_KEY=your_groq_api_key_here
DEEPGRAM_API_KEY=your_deepgram_api_key_here
"@ | Out-File -FilePath .env -Encoding utf8

# Create .env.example
@"
GROQ_API_KEY=your_groq_api_key_here
DEEPGRAM_API_KEY=your_deepgram_api_key_here
"@ | Out-File -FilePath .env.example -Encoding utf8
```

### Windows (Command Prompt):
```cmd
cd WhatsappSupportChatbot

echo GROQ_API_KEY=your_groq_api_key_here > .env
echo DEEPGRAM_API_KEY=your_deepgram_api_key_here >> .env

echo GROQ_API_KEY=your_groq_api_key_here > .env.example
echo DEEPGRAM_API_KEY=your_deepgram_api_key_here >> .env.example
```

### macOS/Linux:
```bash
cd WhatsappSupportChatbot

# Create .env file
cat > .env << EOF
GROQ_API_KEY=your_groq_api_key_here
DEEPGRAM_API_KEY=your_deepgram_api_key_here
EOF

# Create .env.example
cat > .env.example << EOF
GROQ_API_KEY=your_groq_api_key_here
DEEPGRAM_API_KEY=your_deepgram_api_key_here
EOF
```

---

## 🔍 Verify Setup

After creating the `.env` file, test it:

```bash
cd WhatsappSupportChatbot
python -c "from config import GROQ_API_KEY, DEEPGRAM_API_KEY; print('✅ API keys loaded successfully!')"
```

If you see "✅ API keys loaded successfully!", you're all set!

---

## 📁 File Structure

```
WhatsappSupportChatbot/
├── .env                    # Your actual API keys (NEVER commit!)
├── .env.example            # Template (safe to commit)
├── config.py               # Updated to use .env
└── ...
```

---

## ⚠️ Important Notes

1. **Never commit `.env`** - It's already in `.gitignore`
2. **Share `.env.example`** - Others can copy it to create their own `.env`
3. **Keep keys secret** - Don't share your actual API keys
4. **Backup safely** - Store keys in a password manager

---

## 🐛 Troubleshooting

### Error: "GROQ_API_KEY not found"
**Solution**: Make sure `.env` file exists in `WhatsappSupportChatbot/` folder

### Error: "No module named 'dotenv'"
**Solution**: 
```bash
pip install python-dotenv
```
(Already in `requirements.txt`)

### Keys not loading
**Solution**: 
1. Check `.env` file is in the correct folder
2. No spaces around `=` in `.env` file
3. No quotes around values (unless they contain spaces)

---

## ✅ Checklist

- [ ] Created `.env` file with your API keys
- [ ] Created `.env.example` as template
- [ ] Verified `.env` is in `.gitignore`
- [ ] Tested that keys load correctly
- [ ] Deleted old hardcoded keys from any backups

---

**You're now using environment variables securely!** 🎉🔒


