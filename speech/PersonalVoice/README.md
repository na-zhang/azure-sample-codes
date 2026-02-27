# Azure Personal Voice - Complete Setup Guide

Create your own AI voice clone for Chinese-English mixed teaching scenarios using Azure Personal Voice API.

## Overview

This toolkit provides scripts to create and use your Personal Voice:

1. **Record voice samples** (Windows Voice Recorder)
2. **personal_voice_creator.py** - Upload samples and create voice profile
3. **personal_voice_synthesizer.py** - Generate speech with your personal voice

## What is Personal Voice?

Personal Voice is Azure's AI feature that creates a replica of your voice with:
- **Quick Creation**: Only 1 minute of speech needed
- **Multilingual**: Supports 90+ languages including Chinese and English
- **Natural Quality**: Human-like voice synthesis
- **Code-Mixing**: Perfect for Chinese-English teaching scenarios

---

## Prerequisites

### 1. Azure Speech Services Setup

You need an Azure Speech Services resource with Personal Voice enabled:

1. **Create Azure Speech Resource**
   - Go to [Azure Portal](https://portal.azure.com)
   - Create a "Speech Services" resource
   - Copy the Key and Region

2. **Apply for Personal Voice Access**
   - Personal Voice requires approved access
   - Apply here: https://aka.ms/customneural
   - Wait for approval (may take a few days)

3. **Configure Environment Variables**

Create `.env` file in `/home/zhangna/speech/PersonalVoice`:
```bash
AZURE_SPEECH_KEY=your_azure_speech_key
AZURE_SPEECH_REGION=your_region
```

### 2. Install Python Dependencies

```bash
cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate
pip install -r requirements.txt
```

---

## Step-by-Step Workflow

### Step 1: Record Your Voice Samples (Windows)

Since WSL cannot access audio devices directly, use **Windows Voice Recorder**:

#### Open Voice Recorder
Press `Win + S` and search for **"Voice Recorder"**

#### Record 4 Audio Samples

You need to record:
1. **Consent Statement** (15-20 seconds) - MUST use official Azure template
2. **Voice Sample 1** (30 seconds) - Chinese-English mixed teaching content
3. **Voice Sample 2** (30 seconds) - Chinese-English mixed teaching content
4. **Voice Sample 3** (30 seconds) - Chinese-English mixed teaching content

**⚠️ IMPORTANT: Use the Official Azure Consent Statement**

The consent must be **EXACT** or Azure will reject it. For zh-CN (Chinese):

```
我（填入你的姓名）确认我的声音将会被（填入公司名称）使用于创建合成版本语音。
```

**Example:** If your name is "张娜" and company is "个人":
```
我张娜确认我的声音将会被个人使用于创建合成版本语音。
```

**For English** (use locale=en-US in creator script):
```
I [state your first and last name] am aware that recordings of my voice
will be used by [state the name of the company] to create and use
a synthetic version of my voice.
```

#### Voice Sample Scripts (30 seconds each)

**Sample 1:**
```
大家好，欢迎来到今天的课程。Today we will learn about
artificial intelligence and machine learning. 人工智能
是计算机科学的重要分支。Let's explore how neural networks
work together to solve complex problems. 神经网络可以处理
各种复杂的任务。
```

**Sample 2:**
```
现在让我们深入了解深度学习。Deep learning uses multiple
layers to learn patterns. 每一层都会学习不同级别的特征。
For example, in image recognition, 第一层可能识别边缘，
而deeper layers识别更复杂的形状。This hierarchical learning
is what makes deep learning so powerful. 这就是深度学习的力量所在。
```

**Sample 3:**
```
让我们看一个实际的例子。Let's look at a practical example.
当你使用翻译软件时，that's machine learning at work.
机器学习算法分析millions of examples来学习语言模式。
The more data we provide, 模型的准确性就越高。Remember,
practice makes perfect. 多多练习才能掌握这些概念。
```

#### Find Your Recordings

Windows Voice Recorder saves to:
```
C:\Users\[YourUsername]\Documents\Sound recordings\
```

Or click "..." menu in Voice Recorder → "Open file location"

---

### Step 2: Copy & Convert Audio Files to WSL

#### Copy M4A Files to WSL

**Option A: Using File Explorer**
1. Open File Explorer
2. Navigate to your recordings folder
3. Copy all 4 recordings
4. Navigate to: `\\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice`
5. Paste files
6. Rename them clearly (e.g., `consent.m4a`, `sample1.m4a`, etc.)

**Option B: Using PowerShell**
```powershell
# Navigate to recordings folder
cd "C:\Users\[YourUsername]\Documents\Sound recordings"

# Copy to WSL
Copy-Item "Recording.m4a" "\\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice\consent.m4a"
Copy-Item "Recording (2).m4a" "\\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice\sample1.m4a"
Copy-Item "Recording (3).m4a" "\\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice\sample2.m4a"
Copy-Item "Recording (4).m4a" "\\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice\sample3.m4a"
```

#### Convert M4A to WAV (Required Format)

In WSL terminal:

```bash
cd /home/zhangna/speech/PersonalVoice

# Install ffmpeg if needed
sudo apt-get update && sudo apt-get install -y ffmpeg

# Convert to proper WAV format (16kHz, mono, 16-bit)
ffmpeg -i consent.m4a -ar 16000 -ac 1 -sample_fmt s16 consent_statment.wav
ffmpeg -i sample1.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_1.wav
ffmpeg -i sample2.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_2.wav
ffmpeg -i sample3.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_3.wav

# Verify format
file *.wav

# Clean up M4A files
rm *.m4a

# Verify you have all WAV files
ls -lh *.wav
```

You should see 4 WAV files:
- `consent_statment.wav` (15-20 seconds)
- `voice_sample_1.wav` (30 seconds)
- `voice_sample_2.wav` (30 seconds)
- `voice_sample_3.wav` (30 seconds)

---

### Step 3: Create Personal Voice Profile

Now that you have the properly formatted WAV files:

```bash
cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate

# Run the creator script
python personal_voice_creator.py "YourName" "CompanyName"

# Example:
python personal_voice_creator.py "张娜" "个人"
```

**What happens:**
1. ✓ Creates Azure project
2. ✓ Uploads consent statement
3. ⏳ Waits for consent validation (5-10 minutes)
4. ✓ Uploads voice samples
5. ⏳ Trains personal voice model (5-15 minutes)
6. ✓ Saves `personal_voice_config.json` with your Speaker Profile ID

**Expected Output:**
```
============================================================
Azure Personal Voice - Profile Creator
============================================================
✓ Project created successfully
✓ Consent uploaded successfully
⏳ Waiting for consent validation... (This may take 5-10 minutes)
✓ Consent validated successfully!
✓ Personal voice creation initiated
⏳ Waiting for voice creation to complete... (This may take 5-15 minutes)
✓ Voice creation completed successfully!

============================================================
✓ PERSONAL VOICE CREATED SUCCESSFULLY!
============================================================

📝 Configuration saved to: personal_voice_config.json
🔑 Speaker Profile ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

---

### Step 4: Generate Speech with Your Voice

```bash
cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate

# Run synthesizer
python personal_voice_synthesizer.py
```

**Options:**
1. Generate default teaching sample (Chinese-English mixed)
2. Enter custom text for synthesis

**Output:**
- `teaching_sample_personal_[timestamp].mp3` (default)
- `personal_voice_output_[timestamp].mp3` (custom)

---

## Audio Format Requirements

### Recording Format (from Windows)
- **Original**: M4A from Windows Voice Recorder
- **Converted**: WAV (PCM), 16kHz, mono, 16-bit
- **Duration**:
  - Consent: 15-20 seconds
  - Voice samples: 30 seconds each (can be 5-90 seconds)

### Output Format
- **Format**: MP3
- **Sample Rate**: 48kHz
- **Bit Rate**: 192kbps
- **Channels**: Mono

---

## Troubleshooting

### Error: "AudioAndScriptNotMatch"
**Cause**: Your consent audio doesn't match Azure's official template.

**Solution**:
1. Record consent again using the **EXACT** official template shown above
2. Make sure locale matches (zh-CN for Chinese, en-US for English)
3. See [CONSENT_STATEMENT_OFFICIAL.md](CONSENT_STATEMENT_OFFICIAL.md) for details

### Error: Timeout during consent/voice validation
**Cause**: Azure processing takes 5-15 minutes, which is normal.

**Solution**:
- The updated script now waits up to 10 minutes for consent and 15 minutes for voice training
- If it still times out, wait a few more minutes and check status manually
- See [TROUBLESHOOTING_SUMMARY.md](TROUBLESHOOTING_SUMMARY.md) for details

### Error: "No consent file found"
**Cause**: Consent file not detected.

**Solution**:
- Ensure consent file name contains "consent" (e.g., `consent_statment.wav`)
- Make sure it's in WAV format, not M4A

### Error: "AZURE_SPEECH_KEY not set"
**Solution**: Create `.env` file with your Azure credentials:
```bash
AZURE_SPEECH_KEY=your_key_here
AZURE_SPEECH_REGION=westus2
```

### Poor Voice Quality
**Solutions:**
- Record in a quieter environment
- Use a better microphone
- Speak more clearly and naturally
- Record more diverse voice samples
- Ensure samples are properly converted to 16kHz, mono, 16-bit WAV

---

## File Structure

```
PersonalVoice/
├── README.md                           # This file
├── CONSENT_STATEMENT_OFFICIAL.md       # Official consent templates
├── TROUBLESHOOTING_SUMMARY.md          # Detailed troubleshooting
├── requirements.txt                    # Python dependencies
├── .env                                # Azure credentials (you create this)
├── personal_voice_creator.py           # Main creator script
├── personal_voice_synthesizer.py       # Speech synthesis script
├── personal_voice_config.json          # Your voice config (auto-generated)
├── consent_statment.wav                # Your consent recording
├── voice_sample_1.wav                  # Voice sample 1
├── voice_sample_2.wav                  # Voice sample 2
├── voice_sample_3.wav                  # Voice sample 3
└── [generated MP3 files]               # Synthesized speech output
```

---

## Cost Estimation

### Voice Creation
- **Free**: Creating voice profiles (one-time)

### Speech Synthesis
- **Neural TTS**: ~$16 per 1M characters
- **Teaching sample**: ~500 characters = $0.008
- **1 hour lesson**: ~50,000 characters = $0.80

---

## Security & Privacy

### Consent Requirements
- Verbal consent is **required** by Microsoft
- Consent statement must match official template
- Statement acknowledges voice cloning usage

### Data Usage
- Voice samples stored in Azure
- Used only for your personal voice model
- Not used to train other models
- Can be deleted by deleting the project

### Responsible AI
- Only create voices with explicit consent
- Do not impersonate others
- Follow Azure's [Responsible AI guidelines](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-overview)

---

## Resources

- [Personal Voice Overview](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-overview)
- [Personal Voice API Reference](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-create-voice)
- [Add Consent Documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-create-consent)
- [Azure Speech SDK](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-sdk)
- [SSML Reference](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup)

---

## Quick Start Summary

```bash
# 1. Record in Windows Voice Recorder (4 files)
# 2. Copy M4A files to WSL PersonalVoice folder
# 3. Convert and create voice:

cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate

# Convert audio
ffmpeg -i consent.m4a -ar 16000 -ac 1 -sample_fmt s16 consent_statment.wav
ffmpeg -i sample1.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_1.wav
ffmpeg -i sample2.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_2.wav
ffmpeg -i sample3.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_3.wav

# Create voice profile (takes 10-20 minutes)
python personal_voice_creator.py "YourName" "CompanyName"

# Generate speech
python personal_voice_synthesizer.py
```

---

## Support

For issues or questions:
1. Check [TROUBLESHOOTING_SUMMARY.md](TROUBLESHOOTING_SUMMARY.md)
2. Check [CONSENT_STATEMENT_OFFICIAL.md](CONSENT_STATEMENT_OFFICIAL.md) for consent issues
3. Review Azure Speech Service documentation
4. Verify your Azure subscription has Personal Voice access approved
