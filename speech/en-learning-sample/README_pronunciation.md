# Azure Speech Pronunciation Assessment - Continuous Mode

This Python script performs pronunciation assessment on pre-recorded audio files using Azure Speech Service in continuous mode.

## Features

- ✅ Continuous pronunciation assessment for long audio files
- ✅ Supports both scripted (with reference text) and unscripted modes
- ✅ Automatic audio conversion to required format (16kHz, 16-bit, mono WAV)
- ✅ Supports multiple audio formats (MP3, WAV, etc.)
- ✅ Detailed word-by-word and phoneme-level analysis
- ✅ Prosody assessment (intonation and rhythm)
- ✅ Miscue detection (omissions, insertions, mispronunciations)
- ✅ Environment variable configuration from ~/.env

## Prerequisites

1. **Python 3.7+**

2. **Azure Speech Service subscription**
   - Get your key and region from [Azure Portal](https://portal.azure.com)

3. **FFmpeg** (for audio conversion)
   ```bash
   # Ubuntu/Debian
   sudo apt-get install ffmpeg

   # macOS
   brew install ffmpeg
   ```

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Verify your ~/.env file has the required credentials:
   ```bash
   cat ~/.env | grep AZURE_SPEECH
   ```

   Should show:
   ```
   AZURE_SPEECH_KEY=your_key_here
   AZURE_SPEECH_REGION=your_region_here
   ```

## Usage

### Basic Usage (Unscripted Mode)

Assess pronunciation without reference text - useful for free speech:

```bash
python pronunciation_assessment.py audio.wav
```

### Scripted Mode (With Reference Text)

Compare pronunciation against expected text:

```bash
python pronunciation_assessment.py audio.wav "Hello, how are you today?"
```

### Advanced Options

```bash
# Specify language
python pronunciation_assessment.py audio.mp3 --language en-GB

# Save detailed results to JSON
python pronunciation_assessment.py audio.wav "reference text" --output results.json

# With MP3 file (auto-converted to WAV)
python pronunciation_assessment.py PhiEnglish1_left.mp3
```

## Supported Languages

- English: `en-US` (default), `en-GB`, `en-AU`, `en-CA`, `en-IN`
- Chinese: `zh-CN`, `zh-TW`
- Spanish: `es-ES`, `es-MX`
- French: `fr-FR`, `fr-CA`
- German: `de-DE`
- Japanese: `ja-JP`
- Korean: `ko-KR`
- And [many more](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support)

## Output Scores

The script provides several pronunciation metrics (0-100 scale):

- **Pronunciation Score**: Overall pronunciation quality (weighted average)
- **Accuracy Score**: How correctly phonemes are pronounced
- **Fluency Score**: Speech flow and naturalness
- **Completeness Score**: How much of reference text was spoken (scripted mode)
- **Prosody Score**: Intonation, stress, rhythm, and speaking speed

## Example Output

```
🎤 Starting pronunciation assessment...
   Audio: PhiEnglish1_left.mp3
   Language: en-US
   Mode: Unscripted

  Recognized: Hello everyone, welcome to today's lesson.
    ✓ Hello: 98.0
    ✓ everyone: 95.5
    ✓ welcome: 92.0
    ✗ to: 45.0
    ✓ today's: 88.5
    ✓ lesson: 91.0

======================================================================
📊 PRONUNCIATION ASSESSMENT RESULTS
======================================================================

📝 Recognized Text:
   Hello everyone, welcome to today's lesson.

🎯 Overall Scores:
   Pronunciation Score: 85.2/100
   Accuracy Score:      85.0/100
   Fluency Score:       82.5/100
   Completeness Score:  100.0/100
   Prosody Score:       78.0/100

📖 Word-by-Word Analysis (6 words):
   ✓ Correct            Hello           Accuracy:  98.0/100
   ✓ Correct            everyone        Accuracy:  95.5/100
   ✓ Correct            welcome         Accuracy:  92.0/100
   ✗ Mispronounced      to              Accuracy:  45.0/100
   ✓ Correct            today's         Accuracy:  88.5/100
   ✓ Correct            lesson          Accuracy:  91.0/100
```

## Error Types

- **✓ Correct**: Word pronounced correctly
- **✗ Mispronunciation**: Word pronounced incorrectly
- **⊘ Omission**: Expected word was not spoken (scripted mode)
- **+ Insertion**: Extra word was spoken (scripted mode)

## Troubleshooting

### Missing Environment Variables
```
❌ Error: Missing required environment variables!
```
**Solution**: Add credentials to ~/.env:
```bash
echo 'AZURE_SPEECH_KEY=your_key_here' >> ~/.env
echo 'AZURE_SPEECH_REGION=your_region_here' >> ~/.env
```

### FFmpeg Not Found
```
❌ Error: ffmpeg not found
```
**Solution**: Install ffmpeg:
```bash
sudo apt-get install ffmpeg  # Ubuntu/Debian
brew install ffmpeg          # macOS
```

### Audio Format Issues
The script automatically converts audio to the required format (16kHz, 16-bit, mono WAV). Supported input formats include MP3, WAV, M4A, FLAC, etc.

## Reference

Official Microsoft Documentation:
https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-pronunciation-assessment?pivots=programming-language-python

## Notes

- For long audio files (>1 minute), the continuous mode processes the entire file
- Prosody assessment provides insights into speaking rhythm and intonation
- Unscripted mode is useful for evaluating conversational English
- Scripted mode is better for testing specific pronunciation exercises
