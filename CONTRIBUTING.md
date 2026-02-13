# Contributing to WhatsApp Support Chatbot

Thank you for considering contributing to this project! 🎉

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Enhancements](#suggesting-enhancements)

---

## 📜 Code of Conduct

### Our Pledge
We are committed to providing a welcoming and inspiring community for all.

### Our Standards
- **Be respectful** of differing viewpoints and experiences
- **Be collaborative** and help others learn
- **Be patient** with newcomers
- **Be constructive** in feedback

---

## 🤝 How Can I Contribute?

### 1. Reporting Bugs
Found a bug? Help us fix it!

**Before submitting:**
- Check if the bug has already been reported
- Collect relevant information (logs, screenshots, steps to reproduce)

**Submit a bug report:**
- Use the GitHub issue tracker
- Include a clear title and description
- Provide steps to reproduce
- Include error messages and logs
- Specify your environment (OS, Python version, etc.)

### 2. Suggesting Enhancements
Have an idea? We'd love to hear it!

**Before suggesting:**
- Check if it's already been suggested
- Consider if it fits the project's scope

**Submit an enhancement:**
- Use the GitHub issue tracker
- Clearly describe the feature
- Explain why it would be useful
- Provide examples if possible

### 3. Contributing Code
Ready to code? Awesome!

**Types of contributions:**
- Bug fixes
- New features
- Documentation improvements
- Performance optimizations
- Test coverage improvements

---

## 🛠️ Development Setup

### Prerequisites
- Python 3.9+
- Node.js 18+
- Git

### Setup Steps

1. **Fork the repository**
```bash
# Click "Fork" on GitHub
```

2. **Clone your fork**
```bash
git clone https://github.com/YOUR_USERNAME/whatsapp-support-chatbot.git
cd whatsapp-support-chatbot
```

3. **Add upstream remote**
```bash
git remote add upstream https://github.com/ORIGINAL_OWNER/whatsapp-support-chatbot.git
```

4. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

5. **Install dependencies**
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cd WhatsappSupportChatbot
npm install
cd ..
```

6. **Create a branch**
```bash
git checkout -b feature/your-feature-name
```

---

## 📝 Coding Standards

### Python Code Style

**Follow PEP 8:**
```python
# Good
def calculate_confidence_score(similarity: float, threshold: float) -> float:
    """Calculate confidence score based on similarity."""
    return max(0, 1 - (similarity / threshold))

# Bad
def calc(s,t):
    return max(0,1-(s/t))
```

**Use type hints:**
```python
def process_message(sender: str, message: str, chat_id: str) -> str:
    """Process message and return response."""
    pass
```

**Add docstrings:**
```python
def analyze_sentiment(message: str) -> str:
    """
    Analyze the sentiment of a user message.
    
    Args:
        message: The user's message text
        
    Returns:
        Sentiment type (positive, negative, neutral, etc.)
    """
    pass
```

**Use meaningful variable names:**
```python
# Good
confidence_score = 0.85
user_sentiment = "frustrated"

# Bad
cs = 0.85
us = "frustrated"
```

### JavaScript Code Style

**Use modern ES6+ syntax:**
```javascript
// Good
const processMessage = async (message) => {
    const result = await analyzeMessage(message);
    return result;
};

// Bad
function processMessage(message) {
    return analyzeMessage(message);
}
```

**Use meaningful names:**
```javascript
// Good
const messageData = { sender, content, timestamp };

// Bad
const md = { s, c, t };
```

### File Organization

**Keep files focused:**
- One main purpose per file
- Related functions grouped together
- Clear separation of concerns

**Use clear naming:**
```
✅ sentiment_analyzer.py
✅ message_handler.py
❌ utils.py (too generic)
❌ stuff.py (unclear)
```

---

## 🔄 Pull Request Process

### Before Submitting

1. **Update your branch**
```bash
git fetch upstream
git rebase upstream/main
```

2. **Test your changes**
```bash
# Run the bot and test thoroughly
python main.py
```

3. **Check code quality**
```bash
# Format code
black WhatsappSupportChatbot/*.py

# Check linting
flake8 WhatsappSupportChatbot/*.py
```

4. **Update documentation**
- Update README if needed
- Add docstrings to new functions
- Update CHANGELOG

### Submitting

1. **Commit your changes**
```bash
git add .
git commit -m "feat: Add sentiment analysis for frustrated users"
```

**Commit message format:**
```
type: Brief description

Detailed explanation if needed

Fixes #123
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Maintenance tasks

2. **Push to your fork**
```bash
git push origin feature/your-feature-name
```

3. **Create Pull Request**
- Go to GitHub
- Click "New Pull Request"
- Fill in the template
- Link related issues

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement

## Testing
How did you test this?

## Checklist
- [ ] Code follows style guidelines
- [ ] Added/updated tests
- [ ] Updated documentation
- [ ] No breaking changes
- [ ] Tested locally

## Related Issues
Fixes #123
```

### Review Process

1. **Automated checks** must pass
2. **Code review** by maintainer
3. **Requested changes** addressed
4. **Approval** and merge

---

## 🐛 Reporting Bugs

### Bug Report Template

```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Send message '...'
3. See error

**Expected behavior**
What you expected to happen.

**Actual behavior**
What actually happened.

**Screenshots/Logs**
If applicable, add screenshots or log output.

**Environment:**
- OS: [e.g., Windows 10]
- Python Version: [e.g., 3.9.7]
- Node.js Version: [e.g., 18.0.0]

**Additional context**
Any other relevant information.
```

---

## 💡 Suggesting Enhancements

### Enhancement Template

```markdown
**Is your feature request related to a problem?**
A clear description of the problem.

**Describe the solution you'd like**
What you want to happen.

**Describe alternatives you've considered**
Other solutions you thought about.

**Additional context**
Any other relevant information, mockups, examples.

**Would you like to implement this?**
- [ ] Yes, I can work on this
- [ ] No, just suggesting
```

---

## 🧪 Testing Guidelines

### Manual Testing

**Test scenarios:**
1. Greeting messages
2. Technical queries
3. Follow-up questions
4. Vague queries (clarification)
5. Feedback messages
6. Voice messages
7. Images
8. Error handling

### Test Checklist

- [ ] Bot responds to greetings
- [ ] Knowledge base queries work
- [ ] Follow-ups use context
- [ ] Clarification requests work
- [ ] Sentiment detection accurate
- [ ] Confidence scores reasonable
- [ ] Voice transcription works
- [ ] Error messages helpful
- [ ] Logs are clear

---

## 📚 Documentation Guidelines

### Code Documentation

**Add docstrings:**
```python
def classify_intent(message: str, chat_history: List[BaseMessage]) -> str:
    """
    Classify the intent of a message with context awareness.
    
    Args:
        message: The user's message text
        chat_history: Previous conversation messages
        
    Returns:
        Intent type (greeting, issue_query, follow_up, etc.)
        
    Raises:
        Exception: If classification fails, returns default intent
        
    Example:
        >>> classify_intent("Hello", [])
        'greeting'
    """
    pass
```

### README Updates

**When to update:**
- Adding new features
- Changing configuration
- Adding dependencies
- Changing setup process

**What to include:**
- Clear description
- Usage examples
- Configuration options
- Troubleshooting tips

---

## 🎯 Priority Areas

We especially welcome contributions in:

1. **Testing** - Unit tests, integration tests
2. **Documentation** - Tutorials, examples, guides
3. **Performance** - Optimization, caching
4. **Features** - Multi-language, analytics, persistence
5. **Bug Fixes** - Any reported issues

---

## 🏆 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

---

## 📞 Getting Help

**Need help contributing?**
- Open a discussion on GitHub
- Ask in the issue comments
- Check existing documentation

**Questions about the code?**
- Read the documentation first
- Check existing issues
- Open a new issue if needed

---

## 🙏 Thank You!

Every contribution, no matter how small, is valuable and appreciated!

**Ways to contribute:**
- 🐛 Report bugs
- 💡 Suggest features
- 📝 Improve documentation
- 🔧 Fix issues
- ⭐ Star the project
- 📢 Spread the word

---

**Happy Contributing!** 🎉

