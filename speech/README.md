# Azure Speech Services Projects

This folder contains various Azure Speech Services projects and demos.

## Projects

### 📁 PersonalVoice/
**Azure Personal Voice - Voice Cloning**

Create your own AI voice clone for Chinese-English mixed teaching scenarios.

- Clone your voice with just 1 minute of audio
- Generate speech in your voice
- Perfect for multilingual teaching content

**Quick Start:**
```bash
cd PersonalVoice
# See PersonalVoice/README.md for complete instructions
```

**Key Features:**
- ✓ Voice cloning with minimal training data
- ✓ Chinese-English code-mixing support
- ✓ High-quality neural TTS
- ✓ Windows Voice Recorder compatible

[→ See PersonalVoice/README.md for detailed setup](PersonalVoice/README.md)

---

### 📁 en-learning-sample/
**Text-to-Speech demos and experiments**

Various TTS demos and testing scripts.

---

### 📁 pubTTS/
**Public TTS experiments**

Public text-to-speech testing and demos.

---

## Setup

### Python Virtual Environment

All projects share a common virtual environment:

```bash
cd /home/zhangna/speech
source .venv/bin/activate
```

### Azure Credentials

Each project requires Azure Speech Services credentials in a `.env` file:

```bash
AZURE_SPEECH_KEY=your_azure_speech_key
AZURE_SPEECH_REGION=your_region
```

---

## Getting Started

1. **Set up Azure Speech Services**
   - Create a Speech resource in Azure Portal
   - Get your subscription key and region

2. **Choose your project**
   - For voice cloning: [PersonalVoice/](PersonalVoice/)
   - For TTS demos: [51talk/](51talk/) or [pubTTS/](pubTTS/)

3. **Configure credentials**
   - Create `.env` file in the project folder
   - Add your Azure credentials

4. **Run the project**
   - Follow project-specific README instructions

---

## Requirements

- **Python 3.8+**
- **Azure Speech Services subscription**
- **WSL2** (for Windows users)
- **ffmpeg** (for audio conversion)

---

## Common Commands

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies for a project
cd ProjectFolder
pip install -r requirements.txt

# Convert audio files (M4A to WAV)
ffmpeg -i input.m4a -ar 16000 -ac 1 -sample_fmt s16 output.wav
```

---

## Resources

- [Azure Speech Services Documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/)
- [Personal Voice Overview](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-overview)
- [Text-to-Speech Documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/text-to-speech)
- [SSML Reference](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup)

---

## Support

For project-specific questions, see the README in each project folder:
- [PersonalVoice/README.md](PersonalVoice/README.md)
- [PersonalVoice/TROUBLESHOOTING_SUMMARY.md](PersonalVoice/TROUBLESHOOTING_SUMMARY.md)
