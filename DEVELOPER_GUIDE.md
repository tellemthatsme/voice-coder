# Voice Coder - Developer Guide

**Comprehensive documentation for developers contributing to or extending Voice Coder**

---

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [System Components](#system-components)
- [API Documentation](#api-documentation)
- [Development Setup](#development-setup)
- [Adding New Features](#adding-new-features)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

---

## Architecture Overview

### System Design

```
┌─────────────────────────────────────────────────────────────────┐
│                        Voice Coder System                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   Voice     │───▶│  Command     │───▶│  AI Engine   │       │
│  │   Input     │    │  Parser      │    │  (OpenRouter)│       │
│  └─────────────┘    └──────────────┘    └──────────────┘       │
│        │                                         │               │
│        │                                         ▼               │
│        │                                 ┌──────────────┐       │
│        │                                 │    Code      │       │
│        │                                 │  Generator   │       │
│        │                                 └──────────────┘       │
│        │                                         │               │
│        ▼                                         ▼               │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   Voice     │◀───│   Response   │◀───│    File      │       │
│  │   Output    │    │  Formatter   │    │   Manager    │       │
│  └─────────────┘    └──────────────┘    └──────────────┘       │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Voice Input** → Speech Recognition (Google/Local)
2. **Text Command** → Natural Language Parser
3. **Intent Detection** → Route to appropriate handler
4. **AI Processing** → OpenRouter API (Qwen/Gemini)
5. **Code Generation** → File creation and management
6. **Response** → Text-to-Speech output

---

## System Components

### 1. VoiceCoder Class

**Location:** `voice_coder.py`

**Responsibilities:**
- Manage system lifecycle
- Coordinate all components
- Handle main event loop

**Key Methods:**

```python
class VoiceCoder:
    def __init__(self):
        """Initialize all components"""

    def listen(self) -> str:
        """Capture voice input and convert to text"""

    def speak(self, text: str):
        """Convert text to speech output"""

    def generate_code(self, prompt: str) -> str:
        """Generate code using AI"""

    def explain_code(self, code: str) -> str:
        """Explain code in simple terms"""

    def save_code(self, code: str, filename: str):
        """Save generated code to file"""

    def run(self):
        """Main event loop"""
```

### 2. Speech Recognition Module

**Technology:** Google Speech Recognition API (free)

**Configuration:**

```python
recognizer = sr.Recognizer()
recognizer.energy_threshold = 4000  # Adjust for noise
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8  # Seconds of silence
```

**Supported Languages:**
- English (en-US) - default
- Spanish (es-ES)
- French (fr-FR)
- German (de-DE)
- Custom language codes

**Fallback Options:**
- CMU Sphinx (offline)
- Vosk (offline, better accuracy)
- WhisperAI (local, high accuracy)

### 3. Text-to-Speech Module

**Technology:** pyttsx3 (offline, cross-platform)

**Configuration:**

```python
engine = pyttsx3.init()
engine.setProperty('rate', 150)    # Words per minute
engine.setProperty('volume', 0.9)  # 0.0 to 1.0
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)  # Select voice
```

**Voice Options:**
- **Windows:** Microsoft voices (David, Zira, etc.)
- **Mac:** Alex, Samantha, etc.
- **Linux:** eSpeak voices

### 4. AI Integration Module

**Provider:** OpenRouter

**Models Used:**

| Task | Model | Reason |
|------|-------|--------|
| Code Generation | `qwen/qwen3-coder:free` | Optimized for code, free |
| Code Explanation | `google/gemini-2.0-flash-exp:free` | Fast, good explanations |
| General Queries | `meta-llama/llama-3.3-70b-instruct:free` | Versatile, accurate |

**API Configuration:**

```python
def call_openrouter(prompt: str, model: str) -> str:
    headers = {
        'Authorization': f'Bearer {OPENROUTER_API_KEY}',
        'Content-Type': 'application/json'
    }

    data = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': 'You are a coding assistant'},
            {'role': 'user', 'content': prompt}
        ],
        'max_tokens': 2000,
        'temperature': 0.7
    }

    response = requests.post(
        'https://openrouter.ai/api/v1/chat/completions',
        headers=headers,
        json=data
    )

    return response.json()['choices'][0]['message']['content']
```

### 5. File Management Module

**Responsibilities:**
- Save generated code
- Manage file naming
- Handle file conflicts
- Support multiple formats

**Implementation:**

```python
class FileManager:
    def __init__(self, output_dir='generated'):
        self.output_dir = output_dir
        self.counter = 1
        os.makedirs(output_dir, exist_ok=True)

    def save(self, code: str, extension='.py') -> str:
        """Save code and return filename"""
        filename = f"generated_{self.counter}{extension}"
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, 'w') as f:
            f.write(code)

        self.counter += 1
        return filepath

    def list_files(self) -> list:
        """List all generated files"""
        return os.listdir(self.output_dir)
```

---

## API Documentation

### Public API

#### VoiceCoder.listen()

Capture voice input and convert to text.

**Returns:** `str` - Recognized text or `None` if failed

**Example:**
```python
coder = VoiceCoder()
text = coder.listen()
if text:
    print(f"You said: {text}")
```

**Error Handling:**
- `sr.WaitTimeoutError` - No speech detected
- `sr.UnknownValueError` - Could not understand
- `sr.RequestError` - API unavailable

---

#### VoiceCoder.speak(text: str)

Convert text to speech.

**Parameters:**
- `text` (str): Text to speak

**Returns:** None

**Example:**
```python
coder.speak("Code generated successfully!")
```

---

#### VoiceCoder.generate_code(prompt: str) → str

Generate code using AI.

**Parameters:**
- `prompt` (str): Natural language description

**Returns:** `str` - Generated Python code

**Example:**
```python
code = coder.generate_code("Create a function to reverse a string")
print(code)
```

**Model:** Qwen 3 Coder (optimized for code)

---

#### VoiceCoder.explain_code(code: str) → str

Explain code in simple terms.

**Parameters:**
- `code` (str): Code to explain

**Returns:** `str` - Plain English explanation

**Example:**
```python
explanation = coder.explain_code("""
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
""")
print(explanation)
```

**Model:** Gemini 2.0 Flash (fast, good explanations)

---

## Development Setup

### Prerequisites

- Python 3.8+
- Microphone (for voice input)
- Speakers (for voice output)
- OpenRouter API key (free)

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/voice-coder.git
cd voice-coder

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up API key
export OPENROUTER_API_KEY="your_key_here"

# Or create .env file
echo "OPENROUTER_API_KEY=your_key_here" > .env
```

### Running in Development Mode

```bash
# With debug logging
python voice_coder.py --debug

# With custom config
python voice_coder.py --config custom_config.json

# With specific model
python voice_coder.py --model qwen/qwen3-coder:free
```

---

## Adding New Features

### Adding a New Voice Command

1. **Update command parser:**

```python
def parse_command(self, text: str) -> dict:
    text = text.lower()

    # Add new command
    if "debug" in text or "troubleshoot" in text:
        return {
            'action': 'debug',
            'context': text
        }

    # Existing commands...
```

2. **Add handler:**

```python
def handle_debug(self, context: str):
    """Handle debug command"""
    self.speak("Starting debug mode")
    # Debug logic here
```

3. **Update main loop:**

```python
def run(self):
    while True:
        command = self.parse_command(text)

        if command['action'] == 'debug':
            self.handle_debug(command['context'])
```

### Adding a New AI Model

1. **Update model configuration:**

```python
MODELS = {
    'code': 'qwen/qwen3-coder:free',
    'explain': 'google/gemini-2.0-flash-exp:free',
    'new_task': 'your-model-here:free'  # Add here
}
```

2. **Create model-specific method:**

```python
def new_task_with_ai(self, prompt: str) -> str:
    """Use new model for specific task"""
    return self.call_openrouter(
        prompt=prompt,
        model=MODELS['new_task']
    )
```

### Adding Multi-Language Support

```python
class VoiceCoderMultilingual(VoiceCoder):
    def __init__(self, language='en-US'):
        super().__init__()
        self.language = language

    def listen(self) -> str:
        # Override to use custom language
        text = self.recognizer.recognize_google(
            audio,
            language=self.language
        )
        return text
```

---

## Testing

### Unit Tests

**Location:** `tests/test_voice_coder.py`

```python
import unittest
from voice_coder import VoiceCoder

class TestVoiceCoder(unittest.TestCase):
    def setUp(self):
        self.coder = VoiceCoder()

    def test_code_generation(self):
        """Test AI code generation"""
        code = self.coder.generate_code("Create a hello world function")
        self.assertIn("def", code)
        self.assertIn("hello", code.lower())

    def test_code_explanation(self):
        """Test code explanation"""
        code = "def add(a, b): return a + b"
        explanation = self.coder.explain_code(code)
        self.assertIsInstance(explanation, str)
        self.assertGreater(len(explanation), 10)
```

### Integration Tests

```python
def test_full_workflow():
    """Test complete voice → code → explanation flow"""
    coder = VoiceCoder()

    # Simulate voice command
    command = "Create a function to calculate factorial"

    # Generate code
    code = coder.generate_code(command)
    assert "def" in code
    assert "factorial" in code.lower()

    # Explain code
    explanation = coder.explain_code(code)
    assert len(explanation) > 0
```

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_voice_coder.py::TestVoiceCoder::test_code_generation

# With coverage
python -m pytest --cov=voice_coder tests/
```

---

## Deployment

### Local Deployment

```bash
# Create executable
pip install pyinstaller
pyinstaller --onefile voice_coder.py

# Run
./dist/voice_coder
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install audio dependencies
RUN apt-get update && apt-get install -y \
    portaudio19-dev \
    python3-pyaudio \
    espeak

COPY . .

CMD ["python", "voice_coder.py"]
```

### Cloud Deployment (AWS Lambda)

Not recommended for voice input/output, but possible for API mode:

```python
# lambda_handler.py
import json
from voice_coder import VoiceCoder

coder = VoiceCoder()

def lambda_handler(event, context):
    prompt = event['prompt']
    action = event['action']

    if action == 'generate':
        result = coder.generate_code(prompt)
    elif action == 'explain':
        result = coder.explain_code(prompt)

    return {
        'statusCode': 200,
        'body': json.dumps({'result': result})
    }
```

---

## Troubleshooting

### Common Issues

#### 1. Microphone Not Working

**Error:** `OSError: [Errno -9996] Invalid input device`

**Solution:**
```python
# List available devices
import pyaudio
p = pyaudio.PyAudio()
for i in range(p.get_device_count()):
    print(p.get_device_info_by_index(i))

# Use specific device
with sr.Microphone(device_index=1) as source:
    ...
```

#### 2. Speech Recognition Timeout

**Error:** `WaitTimeoutError: listening timed out`

**Solution:**
```python
# Increase timeout
audio = recognizer.listen(source, timeout=15)

# Adjust for ambient noise
recognizer.adjust_for_ambient_noise(source, duration=2)
```

#### 3. API Rate Limiting

**Error:** `429 Too Many Requests`

**Solution:**
```python
import time
from functools import wraps

def rate_limit(calls_per_minute=60):
    min_interval = 60.0 / calls_per_minute
    last_called = [0.0]

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            left_to_wait = min_interval - elapsed
            if left_to_wait > 0:
                time.sleep(left_to_wait)
            ret = func(*args, **kwargs)
            last_called[0] = time.time()
            return ret
        return wrapper
    return decorator

@rate_limit(calls_per_minute=20)
def call_openrouter(...):
    ...
```

---

## Performance Optimization

### Caching AI Responses

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def generate_code_cached(prompt: str) -> str:
    """Cache AI responses for identical prompts"""
    return generate_code(prompt)
```

### Async Processing

```python
import asyncio
import aiohttp

async def generate_code_async(prompt: str) -> str:
    """Non-blocking code generation"""
    async with aiohttp.ClientSession() as session:
        async with session.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers=headers,
            json=data
        ) as response:
            result = await response.json()
            return result['choices'][0]['message']['content']
```

### Reducing Latency

```python
class FastVoiceCoder(VoiceCoder):
    def __init__(self):
        super().__init__()
        # Pre-load TTS engine
        self.tts.say("System ready")
        self.tts.runAndWait()

        # Warm up API connection
        self.generate_code("print('test')")
```

---

## Security Best Practices

### API Key Management

```python
# ❌ NEVER do this
OPENROUTER_API_KEY = "sk-abc123"

# ✅ Always use environment variables
import os
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')

# ✅ Or use a config file (gitignored)
import json
with open('.secrets.json') as f:
    config = json.load(f)
    OPENROUTER_API_KEY = config['openrouter_key']
```

### Input Sanitization

```python
def sanitize_code(code: str) -> str:
    """Remove potentially dangerous code"""
    dangerous = ['os.system', 'subprocess', 'eval', 'exec']
    for keyword in dangerous:
        if keyword in code:
            raise SecurityError(f"Dangerous keyword detected: {keyword}")
    return code
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed contribution guidelines.

**Quick Start:**
1. Fork the repo
2. Create feature branch
3. Make changes
4. Add tests
5. Submit PR

---

## Resources

- [SpeechRecognition Docs](https://pypi.org/project/SpeechRecognition/)
- [pyttsx3 Documentation](https://pyttsx3.readthedocs.io/)
- [OpenRouter API Docs](https://openrouter.ai/docs)
- [Python Audio Guide](https://realpython.com/playing-and-recording-sound-python/)

---

**Happy Coding! 🎤💻**
