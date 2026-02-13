# LangGraph Quick Reference Guide

## 🎯 Intent Types

| Intent | Description | Example |
|--------|-------------|---------|
| `greeting` | Simple greetings | "Hi", "Hello", "Namaste" |
| `issue_query` | Specific technical questions | "How do I deposit using UPI?" |
| `follow_up` | References previous conversation | "What about the minimum?" |
| `clarification` | Providing additional details | "I mean the payment issue" |
| `feedback` | Thanks, complaints, satisfaction | "Thanks!", "This is terrible" |
| `general_query` | Broad platform questions | "Tell me about your platform" |

## 😊 Sentiment Types

| Sentiment | User State | Bot Response Style |
|-----------|-----------|-------------------|
| `positive` | Happy | Warm, encouraging |
| `negative` | Unhappy | Apologetic, solution-focused |
| `neutral` | Standard | Professional, helpful |
| `frustrated` | Experiencing issues | Empathetic, offers escalation |
| `confused` | Needs guidance | Patient, clear examples |
| `satisfied` | Issue resolved | Acknowledging, inviting |

## 📊 Confidence Levels

| Level | Score Range | Behavior | User Message |
|-------|------------|----------|--------------|
| **High** | ≥ 0.75 | Direct answer | None |
| **Medium** | 0.60 - 0.74 | Answer + disclaimer | "If this doesn't help..." |
| **Low** | 0.40 - 0.59 | Tentative + request | "Could you provide more details?" |
| **Very Low** | < 0.40 | Route to general query | Platform overview + suggestions |

## 🔧 Key Functions

### Analysis Functions
```python
classify_intent(message, chat_history) → str
# Returns: greeting, issue_query, follow_up, etc.

analyze_sentiment(message) → str  
# Returns: positive, negative, neutral, frustrated, etc.

check_needs_clarification(message, chat_history) → bool
# Returns: True if query is vague/unclear

extract_query_metadata(message, chat_history) → Dict
# Returns: timestamp, length, word_count, etc.
```

### Handler Functions
```python
handle_greeting(state) → state
# Warm welcome with platform intro

handle_issue_query(state) → state
# Knowledge base search with confidence scoring

handle_follow_up(state) → state
# Context-aware using previous conversation

handle_clarification_request(state) → state
# Politely requests more details

handle_feedback(state) → state
# Sentiment-based acknowledgment

handle_general_query(state) → state
# Platform overview + helpful suggestions
```

### Response Generation
```python
generate_response(
    query: str,
    context: str,
    chat_history: List[BaseMessage],
    confidence: str = "medium",
    sentiment: str = "neutral"
) → str
```

## 🎨 Response Formatting

### Guidelines
- ✅ Short paragraphs (2-3 sentences max)
- ✅ Bullet points for lists
- ✅ Clear headers for sections
- ✅ Emojis sparingly (✅, ❌, 🎮, 💡)
- ✅ Actionable next steps
- ✅ Always offer further help

### Example Structure
```
[Direct answer to question]

[Detailed explanation with:]
• Bullet point 1
• Bullet point 2
• Bullet point 3

[Confidence disclaimer if needed]

[Offer to help further]
```

## 📝 State Fields Reference

```python
state = {
    "messages": [...],              # Conversation messages
    "context": {...},               # Additional context
    "next_action": "issue_query",   # Next handler
    "action_input": {...},          # Handler input
    "intent": "issue_query",        # Classified intent
    "chat_history": [...],          # LangChain messages
    "confidence_score": 0.85,       # Response confidence
    "similarity_score": 0.82,       # KB match score
    "query_metadata": {...},        # Query analytics
    "conversation_stage": "follow_up", # Conversation stage
    "user_sentiment": "frustrated", # User emotion
    "needs_clarification": False,   # Clarity flag
    "retrieved_context": "..."      # KB content
}
```

## 🔍 Logging Emoji Guide

| Emoji | Meaning |
|-------|---------|
| 🔍 | Analysis/Search operations |
| 📊 | Metrics and statistics |
| ✅ | Successful operations |
| ⚠️ | Warnings |
| ❌ | Errors |
| 🎯 | Routing decisions |
| 💬 | General operations |
| 👋 | Greeting handling |
| 🔄 | Follow-up handling |
| 🤖 | Response generation |
| 📋 | Classification |

## ⚙️ Configuration

### Thresholds (in `langraph.py`)
```python
HIGH_CONFIDENCE_THRESHOLD = 0.75
MEDIUM_CONFIDENCE_THRESHOLD = 0.6
LOW_CONFIDENCE_THRESHOLD = 0.4
MAX_DISTANCE = 10.0
```

### Model Settings
```python
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.7,  # 0.0-1.0 (lower=consistent, higher=creative)
    api_key=GROQ_API_KEY
)
```

### Context Window
```python
chat_history[-10:]  # Last 10 messages (5 exchanges)
```

## 🐛 Common Issues & Solutions

### Issue: Low confidence scores for good matches
**Solution**: Adjust `MAX_DISTANCE` value
```python
MAX_DISTANCE = 15.0  # Increase if scores too low
```

### Issue: Too many clarification requests
**Solution**: Make clarification prompt more lenient
```python
# In clarification_prompt, adjust examples
```

### Issue: Wrong intent classification
**Solution**: Add more examples to classification prompt
```python
# In classify_intent(), add to Examples section
```

### Issue: Responses too long
**Solution**: Adjust system prompt
```python
# In response_prompt, emphasize brevity
"Keep responses under 150 words"
```

## 📈 Monitoring Checklist

- [ ] Average confidence score > 0.7
- [ ] Clarification rate < 15%
- [ ] Sentiment distribution balanced
- [ ] Follow-up handling accuracy
- [ ] Error rate < 1%
- [ ] Response time < 3 seconds

## 🚀 Quick Testing

### Test Greeting
```
User: "Hello"
Expected: Warm greeting + platform intro
```

### Test Issue Query
```
User: "How do I deposit money?"
Expected: Detailed steps + confidence indicator
```

### Test Follow-up
```
User: "How do I deposit?"
Bot: [Provides steps]
User: "What's the minimum?"
Expected: Context-aware answer about minimum deposit
```

### Test Clarification
```
User: "It's not working"
Expected: Polite request for specific details
```

### Test Feedback
```
User: "Thanks so much!"
Expected: Warm acknowledgment + invitation
```

## 📚 Documentation Files

- **LANGGRAPH_DOCUMENTATION.md** - Complete technical guide
- **IMPROVEMENTS_SUMMARY.md** - Before/after comparison
- **QUICK_REFERENCE.md** - This file (quick lookup)

## 💡 Best Practices

1. **Monitor confidence scores** - Track trends
2. **Review unclear queries** - Improve knowledge base
3. **Analyze sentiment patterns** - Identify pain points
4. **Test edge cases** - Unusual inputs
5. **Update prompts** - Continuously improve
6. **Check logs regularly** - Catch issues early

## 🎓 Key Metrics to Track

```python
# Log output example
📊 Response Metrics:
   Confidence: 0.85
   Similarity: 0.82
   Intent: issue_query
   Sentiment: neutral
   Stage: follow_up
```

**What to monitor**:
- Average confidence by intent type
- Clarification request rate
- Sentiment distribution
- Response generation time
- Error frequency

---

**Quick Tip**: Use Ctrl+F to search this document for specific terms!

