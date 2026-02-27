# Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Verify Environment Variables
Your Azure credentials are already configured in `~/.env`:
```bash
grep AZURE_SPEECH ~/.env
```

### 3. Run Assessment
```bash
# Simple unscripted assessment
python3 pronunciation_assessment.py PhiEnglish1_left.mp3

# With reference text (scripted)
python3 pronunciation_assessment.py PhiEnglish1_left.mp3 "Your reference text here"

# Save results to JSON
python3 pronunciation_assessment.py PhiEnglish1_left.mp3 --output results.json
```

## 📁 Files Created

- **pronunciation_assessment.py** - Main script (self-contained)
- **requirements.txt** - Python dependencies
- **README_pronunciation.md** - Full documentation
- **test_pronunciation.sh** - Automated test script
- **QUICKSTART.md** - This file

## 🧪 Run Tests

```bash
./test_pronunciation.sh
```

## 📖 Command-Line Options

```
python3 pronunciation_assessment.py <audio_file> [reference_text] [options]

Arguments:
  audio_file          Path to audio file (WAV, MP3, etc.)
  reference_text      Optional reference text for scripted mode

Options:
  --language, -l      Language code (default: en-US)
  --output, -o        Save results to JSON file
  --help, -h          Show help message
```

## 💡 Examples

### Example 1: Assess Left Channel
```bash
python3 pronunciation_assessment.py PhiEnglish1_left.mp3
```

### Example 2: Assess Right Channel with Reference
```bash
python3 pronunciation_assessment.py PhiEnglish1_right.mp3 \
    "Hello everyone, welcome to today's English lesson"
```

### Example 3: British English
```bash
python3 pronunciation_assessment.py audio.wav --language en-GB
```

### Example 4: Save Detailed Results
```bash
python3 pronunciation_assessment.py audio.mp3 \
    --output detailed_results.json
```

## 🎯 What You'll Get

- **Overall Pronunciation Score** (0-100)
- **Accuracy Score** - Phoneme correctness
- **Fluency Score** - Speech flow
- **Completeness Score** - Coverage of reference text
- **Prosody Score** - Intonation and rhythm
- **Word-by-word analysis** with error detection
- **Phoneme-level details** for each word

## 🔧 Troubleshooting

### Issue: Module not found
```bash
pip install azure-cognitiveservices-speech python-dotenv
```

### Issue: FFmpeg not found
```bash
sudo apt-get install ffmpeg
```

### Issue: Azure credentials not set
```bash
echo 'AZURE_SPEECH_KEY=your_key' >> ~/.env
echo 'AZURE_SPEECH_REGION=westus2' >> ~/.env
```

## 📚 More Information

See **README_pronunciation.md** for complete documentation.

## 🌐 Reference

Microsoft Docs: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-pronunciation-assessment
