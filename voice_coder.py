#!/usr/bin/env python3
"""
2-Way Voice Coding System
Voice-to-code and code-to-voice using FREE AI models

Features:
- Voice input → Code generation
- Code explanation → Voice output
- Real-time conversation
- FREE OpenRouter models
- No monthly costs
"""

import os
import json
import requests
from pathlib import Path

try:
    import speech_recognition as sr
    import pyttsx3
except ImportError:
    print("Installing required packages...")
    os.system("pip install SpeechRecognition pyttsx3 pyaudio")
    import speech_recognition as sr
    import pyttsx3

class VoiceCoder:
    """2-way voice coding system"""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.tts = pyttsx3.init()
        self.openrouter_key = self._load_api_key()

        # Configure text-to-speech
        self.tts.setProperty('rate', 150)  # Speed
        self.tts.setProperty('volume', 0.9)  # Volume

    def _load_api_key(self):
        """Load OpenRouter API key"""
        # Try environment variable
        key = os.environ.get('OPENROUTER_API_KEY')
        if key:
            return key

        # Try charm_crush config
        config_file = Path.home() / '.charm_crush' / 'keys.json'
        if config_file.exists():
            with open(config_file, 'r') as f:
                keys = json.load(f)
                return keys.get('openrouter')

        print("⚠️  No OpenRouter API key found!")
        print("Get one free at: https://openrouter.ai/")
        return None

    def listen(self):
        """Listen to voice input and convert to text"""
        with sr.Microphone() as source:
            print("\n🎤 Listening... (speak now)")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

            try:
                audio = self.recognizer.listen(source, timeout=10)
                print("🔄 Processing...")

                text = self.recognizer.recognize_google(audio)
                print(f"📝 You said: {text}")
                return text

            except sr.WaitTimeoutError:
                print("⏱️  Timeout - no speech detected")
                return None
            except sr.UnknownValueError:
                print("❌ Could not understand audio")
                return None
            except Exception as e:
                print(f"❌ Error: {e}")
                return None

    def speak(self, text):
        """Convert text to speech"""
        print(f"\n🔊 Speaking: {text}\n")
        self.tts.say(text)
        self.tts.runAndWait()

    def generate_code(self, voice_input):
        """Generate code from voice input using FREE AI"""
        if not self.openrouter_key:
            return "Error: No API key configured"

        prompt = f"""Convert this request to Python code:

"{voice_input}"

Provide clean, working Python code with comments.
Use best practices and include error handling.
"""

        try:
            response = requests.post(
                'https://openrouter.ai/api/v1/chat/completions',
                headers={
                    'Authorization': f'Bearer {self.openrouter_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': 'qwen/qwen3-coder:free',  # FREE model
                    'messages': [
                        {'role': 'user', 'content': prompt}
                    ]
                },
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                code = result['choices'][0]['message']['content']
                return code
            else:
                return f"Error: {response.status_code} - {response.text}"

        except Exception as e:
            return f"Error: {e}"

    def explain_code(self, code):
        """Explain code in simple terms using FREE AI"""
        if not self.openrouter_key:
            return "Error: No API key configured"

        prompt = f"""Explain this code in simple terms (2-3 sentences max):

```python
{code}
```

Focus on WHAT it does, not HOW it works.
"""

        try:
            response = requests.post(
                'https://openrouter.ai/api/v1/chat/completions',
                headers={
                    'Authorization': f'Bearer {self.openrouter_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': 'google/gemini-2.0-flash-exp:free',  # FREE model
                    'messages': [
                        {'role': 'user', 'content': prompt}
                    ]
                },
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                explanation = result['choices'][0]['message']['content']
                return explanation
            else:
                return f"Error: {response.status_code}"

        except Exception as e:
            return f"Error: {e}"

    def run_interactive(self):
        """Run interactive voice coding session"""
        print("=" * 70)
        print("               2-WAY VOICE CODING SYSTEM")
        print("=" * 70)
        print()
        print("🎤 Voice → Code: Say what you want to build")
        print("📝 Code → Voice: I'll explain code to you")
        print("🆓 Uses 100% FREE AI models")
        print()
        print("Commands:")
        print("  - 'create [description]' → Generate code")
        print("  - 'explain [paste code]' → Explain code")
        print("  - 'quit' or 'exit' → Stop")
        print()
        print("=" * 70)

        while True:
            # Listen for command
            voice_input = self.listen()

            if not voice_input:
                continue

            voice_lower = voice_input.lower()

            # Check for exit
            if 'quit' in voice_lower or 'exit' in voice_lower:
                self.speak("Goodbye! Happy coding!")
                break

            # Code generation
            if 'create' in voice_lower or 'build' in voice_lower or 'write' in voice_lower:
                self.speak("Generating code...")
                code = self.generate_code(voice_input)

                print("\n" + "=" * 70)
                print("GENERATED CODE:")
                print("=" * 70)
                print(code)
                print("=" * 70 + "\n")

                # Save to file
                filename = f"generated_{len(os.listdir('.'))}.py"
                with open(filename, 'w') as f:
                    f.write(code)

                self.speak(f"Code generated and saved to {filename}")

            # Code explanation
            elif 'explain' in voice_lower:
                self.speak("Please paste the code you want me to explain")
                print("\n📋 Paste your code below (press Ctrl+D or Ctrl+Z when done):")

                code_lines = []
                try:
                    while True:
                        line = input()
                        code_lines.append(line)
                except EOFError:
                    pass

                code = '\n'.join(code_lines)

                if code.strip():
                    self.speak("Analyzing code...")
                    explanation = self.explain_code(code)

                    print(f"\n💡 Explanation: {explanation}\n")
                    self.speak(explanation)
                else:
                    self.speak("No code provided")

            else:
                self.speak("I can create code or explain code. Just say create or explain")

if __name__ == "__main__":
    coder = VoiceCoder()
    coder.run_interactive()
