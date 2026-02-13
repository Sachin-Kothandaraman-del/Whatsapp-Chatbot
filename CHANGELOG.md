# Changelog

All notable changes to the WhatsApp Support Chatbot project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] - 2025-10-25

### 🎉 Major Release - Enhanced LangGraph Implementation

### Added
- **6 Intent Types** (previously 2):
  - `greeting` - Simple greetings
  - `issue_query` - Technical questions (enhanced)
  - `follow_up` - Context-aware follow-ups (NEW)
  - `clarification` - User providing details (NEW)
  - `feedback` - Thanks/complaints (NEW)
  - `general_query` - Broad questions (NEW)

- **Sentiment Analysis System**:
  - Detects 6 emotion types: positive, negative, neutral, frustrated, confused, satisfied
  - Adapts response tone based on user emotion
  - Empathetic responses for frustrated users

- **Multi-Level Confidence Scoring**:
  - High confidence (≥75%) - Direct answers
  - Medium confidence (60-74%) - Answer with disclaimer
  - Low confidence (40-59%) - Tentative answer with request for details
  - Very low (<40%) - Routes to general query handler

- **Smart Clarification Detection**:
  - Automatically identifies vague queries
  - Politely requests specific details
  - Provides examples of needed information

- **Enhanced State Management**:
  - 13 state fields (previously 6)
  - `confidence_score`, `similarity_score`, `query_metadata`
  - `conversation_stage`, `user_sentiment`, `needs_clarification`
  - `retrieved_context` for better tracking

- **New Handler Functions**:
  - `handle_clarification_request()` - Requests query details
  - `handle_follow_up()` - Context-aware follow-ups
  - `handle_feedback()` - Sentiment-based acknowledgments

- **Enhanced Logging**:
  - Emoji-coded logs for easy scanning
  - Detailed metrics for every interaction
  - Performance tracking and monitoring

- **Comprehensive Documentation**:
  - `LANGGRAPH_DOCUMENTATION.md` - Complete technical guide
  - `IMPROVEMENTS_SUMMARY.md` - Before/after comparison
  - `QUICK_REFERENCE.md` - Quick lookup guide
  - `README.md` - Full project documentation
  - `QUICKSTART.md` - 5-minute setup guide
  - `CONTRIBUTING.md` - Contribution guidelines

### Changed
- **Intent Classification**: Now context-aware, uses conversation history
- **Response Generation**: Enhanced with confidence and sentiment parameters
- **Error Handling**: Context and sentiment-aware error messages
- **Knowledge Base Search**: Retrieves top 3 matches (previously 1)
- **Chat History**: Maintains last 10 messages (previously 5)

### Improved
- **Response Quality**: More natural, empathetic, and helpful
- **User Experience**: Better understanding of vague queries
- **Context Awareness**: Remembers conversation flow
- **Error Messages**: More helpful and user-friendly
- **Code Organization**: Better separation of concerns

### Fixed
- Import issues in `langraph.py` (added explicit import for `get_relevant_section`)
- Duplicate `extract_pdf_text()` function in `general_query.py`
- Missing type hints in various functions
- Inconsistent error handling

---

## [1.0.0] - 2025-10-01

### Initial Release

### Added
- Basic WhatsApp integration using whatsapp-web.js
- PDF-based knowledge base with FAISS vector search
- LangGraph conversation flow with 2 intent types
- Audio transcription using Deepgram
- Image processing capabilities
- TCP socket communication between Node.js and Python
- Message buffering and queuing system
- Asynchronous message processing
- Auto-cleanup of media files

### Features
- Intent classification (greeting, issue_query)
- Knowledge base semantic search
- Voice message transcription
- Image OCR processing
- Multi-user support
- Error handling and logging

---

## [Unreleased]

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
- [ ] CRM system integration

### Under Consideration
- [ ] Web dashboard for monitoring
- [ ] Rate limiting and abuse prevention
- [ ] User authentication system
- [ ] Conversation export functionality
- [ ] Custom training on specific domains
- [ ] Integration with other messaging platforms

---

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 2.0.0 | 2025-10-25 | Enhanced LangGraph with 6 intents, sentiment analysis |
| 1.0.0 | 2025-10-01 | Initial release with basic functionality |

---

## Migration Guide

### Upgrading from 1.0.0 to 2.0.0

**Breaking Changes:**
- `AgentState` now requires additional fields
- `classify_intent()` now takes `chat_history` parameter
- `generate_response()` signature changed (added `confidence` and `sentiment`)

**Migration Steps:**

1. **Update state initialization** in `main.py`:
```python
# Old
state = AgentState(
    messages=[...],
    context={...},
    next_action="",
    action_input={},
    intent="issue_query",
    chat_history=[]
)

# New
state = AgentState(
    messages=[...],
    context={...},
    next_action="",
    action_input={},
    intent="issue_query",
    chat_history=[],
    confidence_score=0.0,
    similarity_score=0.0,
    query_metadata={},
    conversation_stage="initial",
    user_sentiment=None,
    needs_clarification=False,
    retrieved_context=None
)
```

2. **Update imports** in `langraph.py`:
```python
# Add
from general_query import get_relevant_section
from datetime import datetime
```

3. **No database changes** - All changes are in-memory

4. **Test thoroughly** - New intent types may route differently

**Benefits of Upgrading:**
- 3x more intent types for better routing
- Sentiment-aware responses
- Confidence scoring for transparency
- Better handling of vague queries
- Context-aware follow-ups
- Enhanced logging and monitoring

---

## Support

For questions about changes or upgrades:
- Check the documentation in `WhatsappSupportChatbot/` folder
- Open an issue on GitHub
- Review the migration guide above

---

**Note**: This project follows [Semantic Versioning](https://semver.org/):
- **MAJOR** version for incompatible API changes
- **MINOR** version for backwards-compatible functionality
- **PATCH** version for backwards-compatible bug fixes

