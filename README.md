# 🎮 WhatsApp Support Chatbot for Gaming Odyssey

An intelligent, AI-powered WhatsApp chatbot designed for customer support on Gaming Odyssey, India's premier online gaming platform. Built with advanced conversational AI using LangGraph, LangChain, and Groq's LLaMA 3.3 70B model.

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-18+-green.svg)](https://nodejs.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.0.0-purple.svg)](https://github.com/langchain-ai/langgraph)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [Advanced Features](#-advanced-features)
- [Documentation](#-documentation)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

### 🤖 **Advanced AI Capabilities**
- **6 Intent Types**: Greeting, Issue Query, Follow-up, Clarification, Feedback, General Query
- **Sentiment Analysis**: Detects user emotions (positive, negative, frustrated, confused, satisfied)
- **Multi-Level Confidence Scoring**: High (≥75%), Medium (60-74%), Low (40-59%)
- **Context-Aware Conversations**: Remembers conversation history for intelligent follow-ups
- **Smart Clarification**: Automatically detects vague queries and requests details

### 📚 **Knowledge Management**
- **PDF-Based Knowledge Base**: Extracts and processes FAQ documents
- **FAISS Vector Search**: Semantic similarity search for relevant answers
- **Auto-Refresh System**: Updates knowledge base when PDF is modified
- **Intelligent Chunking**: Uses spaCy for smart text segmentation

### 🎙️ **Multi-Modal Support**
- **Voice Messages**: Transcribes audio using Deepgram API
- **Image Processing**: OCR capabilities for screenshots/receipts
- **Text Messages**: Advanced NLP for text queries
- **Multi-Language**: Supports Hindi-Latin transcription

### 🔄 **Robust Architecture**
- **Asynchronous Processing**: Non-blocking message handling
- **Message Buffering**: Batches rapid messages from users
- **Per-User Queuing**: Prevents message conflicts
- **Auto-Reconnection**: Resilient TCP socket connections
- **Comprehensive Logging**: Emoji-coded logs for easy debugging

### 💬 **WhatsApp Integration**
- **whatsapp-web.js**: Puppeteer-based WhatsApp Web automation
- **QR Code Authentication**: Easy setup via terminal
- **Media Download**: Automatic handling of audio, images, voice notes
- **Real-Time Responses**: Instant message processing and replies

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    WhatsApp User                             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              whatsapp_bot.js (Node.js)                       │
│  - WhatsApp Web.js client                                    │
│  - Media download (audio, images)                            │
│  - QR code authentication                                    │
└──────────────────────┬──────────────────────────────────────┘
                       │ TCP Socket (Port 5050)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                main.py (Python)                              │
│  - TCP server                                                │
│  - Message queuing & buffering                               │
│  - User session management                                   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              langraph.py (AI Engine)                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Agent Analysis                                      │   │
│  │  - Intent Classification (6 types)                   │   │
│  │  - Sentiment Analysis (6 emotions)                   │   │
│  │  - Clarification Detection                           │   │
│  │  - Metadata Extraction                               │   │
│  └─────────────────────────────────────────────────────┘   │
│                       │                                       │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Action Router                                       │   │
│  │  - Intelligent routing based on intent               │   │
│  │  - Handles clarification needs                       │   │
│  └─────────────────────────────────────────────────────┘   │
│                       │                                       │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Handler Functions                                   │   │
│  │  - Greeting Handler                                  │   │
│  │  - Issue Query Handler (with confidence scoring)     │   │
│  │  - Follow-up Handler (context-aware)                 │   │
│  │  - Clarification Handler                             │   │
│  │  - Feedback Handler (sentiment-based)                │   │
│  │  - General Query Handler                             │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│           general_query.py (Knowledge Base)                  │
│  - PDF text extraction (PyMuPDF)                             │
│  - FAISS vector indexing                                     │
│  - Sentence Transformers (BAAI/bge-large-en-v1.5)           │
│  - Semantic similarity search                                │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         media_processing.py (Media Handler)                  │
│  - Deepgram audio transcription                              │
│  - Image OCR processing                                      │
└─────────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Groq API (LLaMA 3.3 70B)                        │
│  - Response generation                                       │
│  - Intent classification                                     │
│  - Sentiment analysis                                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 Prerequisites

### System Requirements
- **Python**: 3.9 or higher
- **Node.js**: 18.x or higher
- **npm**: 9.x or higher
- **Operating System**: Windows, macOS, or Linux
- **RAM**: Minimum 4GB (8GB recommended)
- **Storage**: 2GB free space for dependencies

### API Keys Required
1. **Groq API Key** - For LLaMA 3.3 70B model ([Get it here](https://console.groq.com/))
2. **Deepgram API Key** - For audio transcription ([Get it here](https://deepgram.com/))

---

## 🚀 Installation

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/whatsapp-support-chatbot.git
cd whatsapp-support-chatbot
```

### Step 2: Install Python Dependencies
```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm
```

### Step 3: Install Node.js Dependencies
```bash
cd WhatsappSupportChatbot
npm install
cd ..
```

### Step 4: Configure API Keys
Edit `WhatsappSupportChatbot/config.py`:
```python
# === API KEYS ===
GROQ_API_KEY = "your_groq_api_key_here"
DEEPGRAM_API_KEY = "your_deepgram_api_key_here"
```

**⚠️ IMPORTANT**: Never commit API keys to version control. Use environment variables in production:
```python
import os
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
```

### Step 5: Add Your Knowledge Base
Place your FAQ PDF in the `WhatsappSupportChatbot` directory:
```bash
# Default name is Card-Games.pdf
# Or update PDF_PATH in config.py to your file name
```

---

## ⚙️ Configuration

### config.py Settings

```python
# Directory paths
FOLDER_PATH = "./"
AUDIO_DIR = os.path.join(os.getcwd(), "audios")
IMAGE_DIR = os.path.join(os.getcwd(), "images")

# Network
SOCKET_PORT = 5050  # TCP port for Node.js ↔ Python communication

# Knowledge Base
PDF_PATH = "Card-Games.pdf"  # Your FAQ document
KNOWLEDGE_BASE_FILE = "knowledge_base.json"
EMBEDDINGS_FILE = "embeddings.pkl"

# API Keys
GROQ_API_KEY = "your_key_here"
DEEPGRAM_API_KEY = "your_key_here"
```

### LangGraph Tuning (langraph.py)

```python
# Confidence thresholds
HIGH_CONFIDENCE_THRESHOLD = 0.75
MEDIUM_CONFIDENCE_THRESHOLD = 0.6
LOW_CONFIDENCE_THRESHOLD = 0.4

# Model settings
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.7,  # 0.0 = consistent, 1.0 = creative
    api_key=GROQ_API_KEY
)
```

---

## 🎯 Usage

### Starting the Bot

1. **Navigate to the project directory**:
```bash
cd WhatsappSupportChatbot
```

2. **Run the main script**:
```bash
python main.py
```

3. **Scan the QR code**:
   - A QR code will appear in your terminal
   - Open WhatsApp on your phone
   - Go to **Settings** → **Linked Devices** → **Link a Device**
   - Scan the QR code displayed in the terminal

4. **Wait for initialization**:
```
🚀 Starting WhatsApp Bot...
✅ Initialization complete!
📱 SCAN QR CODE:
[QR code appears here]
CLIENT IS READY!
✅ WhatsApp TCP server started and listening on localhost:5050
```

5. **Start chatting**:
   - Send a message to the WhatsApp number
   - The bot will respond automatically

### Stopping the Bot
Press `Ctrl+C` in the terminal to gracefully shut down.

---

## 📁 Project Structure

```
WhatsappSupportChatbot/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── WhatsappSupportChatbot/
│   ├── main.py                        # Main entry point & TCP server
│   ├── langraph.py                    # AI engine & conversation flow
│   ├── general_query.py               # Knowledge base & FAISS search
│   ├── media_processing.py            # Audio/image processing
│   ├── helpers.py                     # Utility functions
│   ├── config.py                      # Configuration settings
│   ├── whatsapp_bot.js                # WhatsApp Web.js client
│   ├── package.json                   # Node.js dependencies
│   ├── Card-Games.pdf                 # FAQ knowledge base
│   ├── knowledge_base.json            # Processed knowledge base
│   ├── faiss_index.bin                # FAISS vector index
│   ├── embeddings.pkl                 # Cached embeddings
│   ├── audios/                        # Downloaded audio files
│   ├── images/                        # Downloaded images
│   ├── en_core_web_sm/                # spaCy language model
│   ├── node_modules/                  # Node.js packages
│   ├── .wwebjs_auth/                  # WhatsApp session (auto-created)
│   │
│   ├── LANGGRAPH_DOCUMENTATION.md     # Complete LangGraph guide
│   ├── IMPROVEMENTS_SUMMARY.md        # Enhancement details
│   └── QUICK_REFERENCE.md             # Quick lookup guide
```

---

## 🎨 Advanced Features

### 1. Intent Classification

The bot recognizes 6 intent types:

| Intent | Example | Handler |
|--------|---------|---------|
| `greeting` | "Hello", "Hi" | Warm welcome |
| `issue_query` | "How do I deposit?" | Knowledge base search |
| `follow_up` | "What about minimum?" | Context-aware |
| `clarification` | "I mean payment" | Acknowledges details |
| `feedback` | "Thanks!", "Terrible" | Sentiment-based |
| `general_query` | "Tell me about platform" | Overview + suggestions |

### 2. Sentiment Analysis

Detects user emotions and adapts responses:

- **Positive/Satisfied** → Warm, encouraging tone
- **Frustrated** → Empathetic, offers escalation
- **Confused** → Patient, clear examples
- **Neutral** → Professional, helpful

### 3. Confidence Scoring

```python
High (≥75%)    → Direct answer
Medium (60-74%) → Answer + "If this doesn't help..."
Low (40-59%)    → Tentative + "Could you provide more details?"
Very Low (<40%) → General query handler
```

### 4. Smart Clarification

**User**: "It's not working"

**Bot**: 
```
I understand you're experiencing an issue. To help you better, 
could you please provide more details?

For example:
• What specifically isn't working? (login, payment, game, etc.)
• What error message do you see?
• When did this problem start?
```

### 5. Context-Aware Follow-ups

**Conversation**:
```
User: "How do I deposit money?"
Bot: [Provides deposit instructions]

User: "What's the minimum?"
Bot: [Understands context, provides minimum deposit amount]
```

### 6. Multi-Modal Processing

- **Voice Messages**: Transcribed using Deepgram
- **Images**: OCR processing for receipts/screenshots
- **Text**: Advanced NLP with LangChain

---

## 📚 Documentation

### Core Documentation
- **[LANGGRAPH_DOCUMENTATION.md](WhatsappSupportChatbot/LANGGRAPH_DOCUMENTATION.md)** - Complete technical guide
- **[IMPROVEMENTS_SUMMARY.md](WhatsappSupportChatbot/IMPROVEMENTS_SUMMARY.md)** - Enhancement details
- **[QUICK_REFERENCE.md](WhatsappSupportChatbot/QUICK_REFERENCE.md)** - Quick lookup guide

### Key Concepts

#### State Management
```python
AgentState = {
    "messages": [...],              # Conversation messages
    "intent": "issue_query",        # Classified intent
    "user_sentiment": "frustrated", # User emotion
    "confidence_score": 0.85,       # Response confidence
    "similarity_score": 0.82,       # KB match score
    "conversation_stage": "follow_up",
    "needs_clarification": False,
    ...
}
```

#### Handler Flow
```
User Message
    ↓
Agent Analysis (intent, sentiment, clarity)
    ↓
Action Router (intelligent routing)
    ↓
Handler Function (greeting, issue, follow-up, etc.)
    ↓
Response Generator (context & sentiment-aware)
    ↓
User Response
```

---

## 🔍 Monitoring & Logging

### Log Format
The system uses emoji-coded logs for easy scanning:

```
🔍 Analyzing message: How do I deposit money?
📊 Analysis Results:
   Intent: issue_query
   Sentiment: neutral
   Needs Clarification: false
   Conversation Stage: initial
✅ High confidence match (score: 0.85)
🤖 Generating response with confidence: high, sentiment: neutral
✅ Generated response (245 chars)
📊 Response Metrics:
   Confidence: 0.85
   Similarity: 0.82
   Intent: issue_query
   Sentiment: neutral
```

### Emoji Legend
- 🔍 Analysis/Search
- 📊 Metrics
- ✅ Success
- ⚠️ Warnings
- ❌ Errors
- 🎯 Routing
- 💬 Operations
- 👋 Greetings
- 🔄 Follow-ups
- 🤖 Generation

---

## 🐛 Troubleshooting

### Common Issues

#### 1. QR Code Not Appearing
**Problem**: Terminal doesn't show QR code

**Solution**:
```bash
# Install qrcode-terminal globally
npm install -g qrcode-terminal

# Or check terminal supports Unicode
```

#### 2. WhatsApp Client Timeout
**Problem**: "WhatsApp client initialization timed out"

**Solution**:
- Ensure stable internet connection
- Scan QR code within 60 seconds
- Check if WhatsApp Web is accessible in browser
- Restart the bot and try again

#### 3. Low Confidence Scores
**Problem**: Bot always routes to general query

**Solution**:
```python
# In langraph.py, adjust MAX_DISTANCE
MAX_DISTANCE = 15.0  # Increase if scores too low
```

#### 4. Import Errors
**Problem**: `ModuleNotFoundError: No module named 'X'`

**Solution**:
```bash
# Reinstall dependencies
pip install -r requirements.txt

# For spaCy model
python -m spacy download en_core_web_sm
```

#### 5. TCP Connection Failed
**Problem**: "Socket error: ECONNREFUSED"

**Solution**:
- Ensure Python server starts before Node.js client
- Check port 5050 is not in use
- Verify firewall settings

#### 6. PDF Not Processing
**Problem**: "Failed to extract text from PDF"

**Solution**:
- Ensure PDF exists at specified path
- Check PDF is not encrypted/password-protected
- Verify PDF contains extractable text (not scanned images)

#### 7. API Key Errors
**Problem**: "Invalid API key" or "Unauthorized"

**Solution**:
- Verify API keys are correct in `config.py`
- Check API key quotas/limits
- Ensure no extra spaces in keys

---

## 🔧 Development

### Running Tests
```bash
# Test TCP connection
python WhatsappSupportChatbot/tcp_test_server.py
# In another terminal:
node WhatsappSupportChatbot/tcp_test_client.js
```

### Debugging Mode
```python
# In main.py, enable debug logging
logging.basicConfig(level=logging.DEBUG)

# In langraph.py, add verbose logging
logger.setLevel(logging.DEBUG)
```

### Adjusting Thresholds
```python
# In langraph.py
HIGH_CONFIDENCE_THRESHOLD = 0.75  # Stricter matching
MEDIUM_CONFIDENCE_THRESHOLD = 0.6
LOW_CONFIDENCE_THRESHOLD = 0.4

# Model temperature
temperature=0.7  # Lower = more consistent
```

---

## 📈 Performance Optimization

### Tips for Better Performance

1. **Knowledge Base**:
   - Keep PDF well-structured and organized
   - Update regularly with common queries
   - Use clear, concise language

2. **Embeddings**:
   - Cache embeddings (already implemented)
   - Refresh only when PDF changes
   - Use appropriate chunk sizes

3. **Response Time**:
   - Adjust buffer timeout (default: 2 seconds)
   - Optimize prompt lengths
   - Use faster embedding models if needed

4. **Memory Usage**:
   - Limit chat history (default: 10 messages)
   - Clean up old media files (auto-cleanup: 15 minutes)
   - Monitor FAISS index size

---

## 🚀 Deployment

### Production Checklist

- [ ] Move API keys to environment variables
- [ ] Set up proper logging (file-based)
- [ ] Configure error monitoring (Sentry, etc.)
- [ ] Set up database for conversation persistence
- [ ] Implement rate limiting
- [ ] Add user authentication
- [ ] Set up backup system
- [ ] Configure auto-restart (PM2, systemd)
- [ ] Set up monitoring dashboard
- [ ] Document deployment process

### Using Environment Variables

Create `.env` file:
```bash
GROQ_API_KEY=your_groq_key
DEEPGRAM_API_KEY=your_deepgram_key
```

Update `config.py`:
```python
from dotenv import load_dotenv
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
```

### Using PM2 (Process Manager)
```bash
# Install PM2
npm install -g pm2

# Start bot
pm2 start main.py --interpreter python --name whatsapp-bot

# Monitor
pm2 logs whatsapp-bot

# Auto-restart on crash
pm2 startup
pm2 save
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use meaningful variable names
- Add docstrings to functions
- Update documentation for new features
- Test thoroughly before submitting

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

### Technologies Used
- **[LangGraph](https://github.com/langchain-ai/langgraph)** - State-based conversation flow
- **[LangChain](https://github.com/langchain-ai/langchain)** - LLM framework
- **[Groq](https://groq.com/)** - Fast LLM inference
- **[whatsapp-web.js](https://wwebjs.dev/)** - WhatsApp Web automation
- **[FAISS](https://github.com/facebookresearch/faiss)** - Vector similarity search
- **[Sentence Transformers](https://www.sbert.net/)** - Text embeddings
- **[Deepgram](https://deepgram.com/)** - Audio transcription
- **[spaCy](https://spacy.io/)** - NLP processing

### Special Thanks
- LangChain team for excellent documentation
- whatsapp-web.js community for support
- Open source contributors

---

## 📞 Support

### Getting Help
- **Documentation**: Check the docs in `WhatsappSupportChatbot/` folder
- **Issues**: Open an issue on GitHub
- **Discussions**: Join GitHub Discussions

### Contact
- **Email**: your.email@example.com
- **GitHub**: [@yourusername](https://github.com/yourusername)

---

## 🗺️ Roadmap

### Planned Features
- [ ] Conversation persistence (database storage)
- [ ] User profiles and preferences
- [ ] Multi-language support
- [ ] Analytics dashboard
- [ ] A/B testing framework
- [ ] Human agent escalation
- [ ] Proactive suggestions
- [ ] Voice response generation
- [ ] Image generation for visual guides
- [ ] Integration with CRM systems

---

## 📊 Stats

- **Lines of Code**: ~2,500+
- **Dependencies**: 110+ Python packages, 3 Node.js packages
- **Intent Types**: 6
- **Handler Functions**: 6
- **State Fields**: 13
- **Documentation Pages**: 4

---

## ⭐ Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Made with ❤️ for Gaming Odyssey**

*Last Updated: October 2025*

