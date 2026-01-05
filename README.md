<div align="center">

# 👁️🎤 EyeVoice Buddy

### **Hands-Free Computer Control for Everyone**

*Empowering users with disabilities through eye tracking and voice commands*

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows-0078D6.svg)](https://www.microsoft.com/windows)
[![Status: Production](https://img.shields.io/badge/Status-Production-success.svg)]()

[Features](#-features) • [Installation](#-installation) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [Contributing](#-contributing)

</div>

---

## 🌟 Overview

**EyeVoice Buddy** is a production-ready desktop accessibility application that enables hands-free computer operation through:
- **👁️ Eye Tracking** - Control your cursor with eye movements
- **🎤 Voice Commands** - Execute tasks using natural language
- **🤖 AI-Powered** - Local AI models for privacy and speed

Perfect for users with motor disabilities, ALS patients, quadriplegics, or anyone seeking hands-free computer interaction.

---

## ✨ Features

### 👁️ **Eye Tracking Mouse Control**
- **Gaze-Based Cursor** - Move the cursor by looking at your screen
- **Facial Gestures** - Click, drag, and scroll using eye winks and facial expressions
- **Auto-Calibration** - Adaptive tracking that improves with use
- **Smooth Movement** - Advanced filtering eliminates jitter

| Gesture | Action |
|---------|--------|
| Left Eye Wink | Left Click |
| Right Eye Wink | Right Click |
| Long Left Wink (1s+) | Toggle Drag Mode |
| Smile | Double Click |
| Head Nod Down | Toggle Scroll Mode |

### 🎤 **AI Voice Assistant**

#### **Offline-First Speech Recognition**
- **Faster-Whisper** - Lightning-fast local speech-to-text
- **Multi-Language** - English, Spanish, French, German, Hindi, and more
- **No Internet Required** - Works completely offline
- **Online Fallback** - Google Speech API for enhanced accuracy

#### **Comprehensive Voice Commands**

**System Control**
```
"Volume up" / "Volume down" / "Set volume to 50"
"Open Chrome" / "Close window"
"Minimize" / "Maximize"
```

**File Operations**
```
"Create file notes.txt"
"Read file document.txt"
"List files on desktop"
"Open file presentation.pptx"
```

**Web & Browser**
```
"Search for Python tutorials"
"Play Bohemian Rhapsody on YouTube"
"New tab" / "Close tab" / "Refresh page"
```

**Google Workspace Integration**
```
"Check my emails"
"What's on my schedule?"
"List my files in Drive"
"Send email to john@example.com saying I'll be late"
"Create a meeting"
```

**AI Features**
```
"Read my screen" - AI describes what's on your screen
"Open keyboard" - Virtual keyboard for eye-typing
"What's the weather?" - Conversational AI responses
```

### 🤖 **AI Models**

- **MediaPipe Face Mesh** - Real-time facial landmark detection (478 points)
- **Faster-Whisper** - Optimized speech recognition (4x faster than OpenAI Whisper)
- **GPT4All** - Local conversational AI (2GB model, runs on CPU)
- **Google Gemini** - Cloud-based vision and language AI (optional)

### 🎨 **User Interface**

- **Modern Dark Theme** - Eye-friendly glassmorphism design
- **System Tray** - Runs in background, always accessible
- **Virtual Keyboard** - On-screen keyboard for eye-typing
- **Camera Feed** - Real-time visualization of eye tracking
- **Settings Panel** - Customize sensitivity, language, and more

---

## 📦 Installation

### Prerequisites
- **Windows 10/11** (64-bit)
- **Python 3.11** or higher
- **Webcam** (for eye tracking)
- **Microphone** (for voice commands)
- **4GB RAM** minimum (8GB recommended)

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/EyeVoice_Buddy.git
cd EyeVoice_Buddy
```

### Step 2: Create Virtual Environment
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Download AI Models
Models will auto-download on first run, or manually download:
```bash
python scripts/download_model.py
```

### Step 5: Run the Application
```bash
python src/main.py
```

---

## 🚀 Quick Start

### First-Time Setup

1. **Grant Permissions** - Allow camera and microphone access when prompted
2. **Calibrate Eye Tracking** - Look at different parts of your screen to improve accuracy
3. **Test Voice Commands** - Say "volume up" to test the voice assistant
4. **Configure Settings** - Adjust sensitivity and language in the settings panel

### Basic Usage

#### Eye Tracking
1. Enable eye tracking from the main window
2. Look at your target location
3. Wink your left eye to click
4. Wink your right eye to right-click

#### Voice Commands
1. Simply speak your command (no wake word needed)
2. Wait for audio feedback
3. The system will execute your command

#### Hybrid Mode
- Use voice to open the virtual keyboard: "Open keyboard"
- Use your eyes to position the cursor over letters
- Wink to type each character

---

## 📚 Documentation

### User Guides
- [Voice Commands Reference](docs/voice_commands.md) - Complete list of supported commands
- [Advanced Features](docs/advanced_commands.md) - Google Workspace integration
- [Build Instructions](BUILD_INSTRUCTIONS.md) - Create standalone executable

### Technical Documentation
- [Architecture Overview](architecture.md) - System design and components
- [Technical Documentation](EyeVoice_Buddy_Technical_Documentation.docx) - Comprehensive technical guide

---

## 🛠️ Technology Stack

### Core Technologies
- **Python 3.11** - Primary language
- **PySide6** - Qt-based GUI framework
- **MediaPipe 0.10.9** - Face mesh and iris tracking
- **OpenCV** - Video capture and processing

### AI & Machine Learning
- **Faster-Whisper** - Speech-to-text (CTranslate2 optimized)
- **GPT4All** - Local LLM for conversational AI
- **Google Gemini** - Cloud AI for vision and language
- **scikit-learn** - Intent classification

### System Integration
- **PyAutoGUI** - GUI automation
- **pycaw** - Windows audio control
- **pyttsx3** - Text-to-speech
- **Google APIs** - Workspace integration (Gmail, Calendar, Drive)

---

## 🏗️ Project Structure

```
EyeVoice_Buddy/
├── src/
│   ├── vision/          # Eye tracking and gesture detection
│   ├── voice/           # Speech recognition and command processing
│   ├── automation/      # Mouse control and system operations
│   ├── ui/              # User interface components
│   └── core/            # Event bus, config, logging
├── assets/              # Icons and resources
├── config/              # Configuration templates
├── docs/                # Documentation
├── models/              # AI models (auto-downloaded)
├── scripts/             # Utility scripts
├── requirements.txt     # Python dependencies
└── build_exe.ps1        # Build standalone executable
```

---

## 🎯 Roadmap

- [ ] **Multi-Monitor Support** - Track which screen user is viewing
- [ ] **Custom Gestures** - User-defined facial gesture training
- [ ] **Voice Profiles** - Multi-user support with voice recognition
- [ ] **Mobile Companion** - Control desktop from smartphone
- [ ] **Plugin System** - Third-party extensions
- [ ] **GPU Acceleration** - CUDA support for faster processing
- [ ] **Linux & macOS** - Cross-platform support

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### Ways to Contribute
- 🐛 **Report Bugs** - Open an issue with detailed reproduction steps
- 💡 **Suggest Features** - Share your ideas for improvements
- 📝 **Improve Documentation** - Help make the docs clearer
- 🔧 **Submit Pull Requests** - Fix bugs or add features

### Development Setup
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Test thoroughly
5. Commit: `git commit -m 'Add amazing feature'`
6. Push: `git push origin feature/amazing-feature`
7. Open a Pull Request

### Code Style
- Follow PEP 8 guidelines
- Add docstrings to functions and classes
- Include type hints where appropriate
- Write meaningful commit messages

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

### Open Source Libraries
- **MediaPipe** by Google - Face mesh technology
- **Faster-Whisper** by Systran - Optimized speech recognition
- **GPT4All** by Nomic AI - Local language models
- **PySide6** by Qt Company - GUI framework

### Inspiration
This project was created to make computers accessible to everyone, regardless of physical ability. Special thanks to the accessibility community for their feedback and support.

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/EyeVoice_Buddy/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/EyeVoice_Buddy/discussions)
- **Email**: your.email@example.com

---

## ⭐ Star History

If you find this project helpful, please consider giving it a star! ⭐

---

<div align="center">

**Made with ❤️ for accessibility**

[⬆ Back to Top](#-eyevoice-buddy)

</div>
