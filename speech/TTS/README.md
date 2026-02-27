# Dragon HD TTS Voice Sample Generator

Personal voice sample generator using Azure's Dragon HD TTS model for Chinese-English mixed teaching scenarios.

## Quick Start

```bash
# Generate default teaching sample (outputs to current directory)
python dragon_tts_voice_sample.py

# Generate custom text
python dragon_tts_voice_sample.py "Hello! 你好！Welcome to the lesson."

# Run examples
python example_usage.py
```

**Output location:** All MP3 files are saved in the **current directory** where you run the script.

## Features

- Uses Azure's latest Dragon HD Neural TTS voices
- Supports Chinese-English code-mixing for teaching scenarios
- High-quality audio output (48kHz, 192kbps MP3)
- SSML support for prosody control (rate, pitch, breaks)
- Multilingual voice support

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Azure Speech Credentials

You need an Azure Speech Services subscription key and region.

**Option A: Environment Variables**
```bash
export AZURE_SPEECH_KEY='your_azure_speech_key'
export AZURE_SPEECH_REGION='your_region'  # e.g., 'eastus', 'westus'
```

**Option B: .env File**
Create a `.env` file in the speech folder:
```
AZURE_SPEECH_KEY=your_azure_speech_key
AZURE_SPEECH_REGION=your_region
```

Then load it in your script:
```python
from dotenv import load_dotenv
load_dotenv()
```

### 3. Get Azure Speech Key

If you don't have an Azure Speech key:

1. Go to [Azure Portal](https://portal.azure.com)
2. Create a "Speech Services" resource
3. Copy the Key and Region from the resource's "Keys and Endpoint" page

Free tier includes:
- 0.5M characters/month for Neural voices
- Perfect for testing and personal projects

## Usage

### Generate Default Teaching Sample

```bash
python dragon_tts_voice_sample.py
```

This will create a Chinese-English mixed teaching scenario sample in the **current directory**.

### Generate Custom Text from Command Line

**NEW:** You can now provide custom text directly as a command-line argument:

```bash
# Simple text
python dragon_tts_voice_sample.py "Hello world! 大家好！"

# Chinese-English mixed
python dragon_tts_voice_sample.py "今天我们学习编程。Today we learn programming."

# Multiple sentences
python dragon_tts_voice_sample.py "Welcome to the lesson. 欢迎来到今天的课程。Let's get started!"
```

Output file will be saved in the **current directory** as `custom_sample_TIMESTAMP.mp3`.

### Use as a Module

```python
from dragon_tts_voice_sample import DragonTTSVoiceSample

# Initialize
tts = DragonTTSVoiceSample()

# Generate teaching sample (saves to current directory)
output_file = tts.generate_teaching_sample()

# Generate custom sample
custom_text = """
今天我们学习Python编程。
Let's start with variables and data types.
变量是存储数据的容器。
"""
tts.generate_custom_sample(custom_text, "my_lesson.mp3")

# Specify output folder
tts.generate_custom_sample(custom_text, "lesson.mp3", output_folder="/path/to/folder")
```

## Voice Model

- **Voice**: `zh-CN-XiaoxiaoMultilingualNeural`
- **Type**: Dragon HD Neural TTS
- **Languages**: Chinese (Mandarin) + English
- **Quality**: High-fidelity, natural-sounding
- **Features**: Multilingual, emotion support, prosody control

## Teaching Scenario Example

The default sample includes:
- Greetings in Chinese
- Technical terms in English
- Explanations in both languages
- Natural code-mixing for education
- Proper pauses and prosody

## Customization

### Change Voice

Azure offers multiple Chinese voices:
```python
# Female voices
self.speech_config.speech_synthesis_voice_name = "zh-CN-XiaoxiaoMultilingualNeural"  # Default
self.speech_config.speech_synthesis_voice_name = "zh-CN-XiaoyiNeural"

# Male voices
self.speech_config.speech_synthesis_voice_name = "zh-CN-YunxiNeural"
self.speech_config.speech_synthesis_voice_name = "zh-CN-YunjianNeural"
```

### Adjust Prosody

```python
teaching_text = """
<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='zh-CN'>
    <voice name='zh-CN-XiaoxiaoMultilingualNeural'>
        <prosody rate="+10%" pitch="+5%">
            Faster and slightly higher pitch
        </prosody>
    </voice>
</speak>
"""
```

## Output

- **Format**: MP3
- **Sample Rate**: 48kHz
- **Bit Rate**: 192kbps
- **Location**: Current directory (where you run the script)
  - Default teaching sample: `teaching_sample_TIMESTAMP.mp3`
  - Custom text: `custom_sample_TIMESTAMP.mp3`
  - Custom filename: As specified in code

## Troubleshooting

### Error: AZURE_SPEECH_KEY not set
Make sure you've exported the environment variable or created a .env file.

### Error: Speech synthesis canceled
- Check your Azure subscription key is valid
- Verify your region is correct
- Ensure you have quota remaining (free tier: 0.5M chars/month)

### No audio output
- Check the output folder exists and has write permissions
- Verify the file path in the output message

## References

- [Azure Speech Services Documentation](https://learn.microsoft.com/azure/cognitive-services/speech-service/)
- [Dragon HD Neural TTS](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/march-2025-azure-ai-speech%E2%80%99s-hd-voices-are-generally-available-and-more/4398951)
- [SSML Reference](https://learn.microsoft.com/azure/cognitive-services/speech-service/speech-synthesis-markup)
