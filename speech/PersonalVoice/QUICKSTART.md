# Personal Voice - Quick Start Guide

## TL;DR - Complete Workflow

```bash
# === STEP 1: Record in Windows ===
# Use Windows Voice Recorder to record:
# 1. Consent (15-20s) - Use EXACT official template!
# 2. Sample 1 (30s) - Chinese-English mixed
# 3. Sample 2 (30s) - Chinese-English mixed
# 4. Sample 3 (30s) - Chinese-English mixed

# === STEP 2: Copy & Convert ===
cd /home/zhangna/speech/PersonalVoice

# Copy M4A files from Windows:
# From: C:\Users\[YourUsername]\Documents\Sound recordings\
# To:   \\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice

# Convert M4A to WAV
ffmpeg -i consent.m4a -ar 16000 -ac 1 -sample_fmt s16 consent_statment.wav
ffmpeg -i sample1.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_1.wav
ffmpeg -i sample2.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_2.wav
ffmpeg -i sample3.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_3.wav
rm *.m4a

# === STEP 3: Create Voice Profile ===
cd /home/zhangna/speech
source .venv/bin/activate
cd PersonalVoice

python personal_voice_creator.py "YourName" "CompanyName"
# Wait 10-20 minutes for Azure to process

# === STEP 4: Generate Speech ===
python personal_voice_synthesizer.py
```

---

## Official Consent Statement (MUST USE EXACT TEXT!)

### Chinese (zh-CN)
```
我（填入你的姓名）确认我的声音将会被（填入公司名称）使用于创建合成版本语音。
```

**Example:** "我张娜确认我的声音将会被个人使用于创建合成版本语音。"

### English (en-US)
```
I [state your first and last name] am aware that recordings of my voice
will be used by [state the name of the company] to create and use
a synthetic version of my voice.
```

**Example:** "I Zhang Na am aware that recordings of my voice will be used by Personal to create and use a synthetic version of my voice."

⚠️ **Do NOT modify this text!** Azure will reject it if it doesn't match exactly.

---

## Voice Sample Scripts (30 seconds each)

### Sample 1: AI & Machine Learning
```
大家好，欢迎来到今天的课程。Today we will learn about
artificial intelligence and machine learning. 人工智能
是计算机科学的重要分支。Let's explore how neural networks
work together to solve complex problems. 神经网络可以处理
各种复杂的任务。
```

### Sample 2: Deep Learning
```
现在让我们深入了解深度学习。Deep learning uses multiple
layers to learn patterns. 每一层都会学习不同级别的特征。
For example, in image recognition, 第一层可能识别边缘，
而deeper layers识别更复杂的形状。This hierarchical learning
is what makes deep learning so powerful. 这就是深度学习的力量所在。
```

### Sample 3: Practical Example
```
让我们看一个实际的例子。Let's look at a practical example.
当你使用翻译软件时，that's machine learning at work.
机器学习算法分析millions of examples来学习语言模式。
The more data we provide, 模型的准确性就越高。Remember,
practice makes perfect. 多多练习才能掌握这些概念。
```

---

## Expected Timeline

| Step | Duration | What Happens |
|------|----------|--------------|
| Record in Windows | ~5 min | Manual recording |
| Copy & convert files | ~2 min | File transfer + ffmpeg |
| Upload & consent validation | ~7 min | Azure processes consent |
| Voice training | ~7 min | Azure trains voice model |
| **Total** | **~20 min** | From recording to ready |

---

## Troubleshooting

### "AudioAndScriptNotMatch" Error
→ You didn't use the EXACT official consent template
→ Record again with the exact text above

### Script times out
→ Normal! Azure takes 10-20 minutes total
→ Wait patiently, it will complete

### Can't record in WSL
→ Use Windows Voice Recorder instead
→ Copy M4A files to WSL and convert with ffmpeg

### No .env file error
→ Create `.env` with your Azure credentials:
```
AZURE_SPEECH_KEY=your_key_here
AZURE_SPEECH_REGION=westus2
```

---

## File Checklist

Before running creator script, verify you have:

```bash
cd PersonalVoice
ls -lh *.wav
```

You should see:
- ✓ `consent_statment.wav` (~300-500 KB)
- ✓ `voice_sample_1.wav` (~700-900 KB)
- ✓ `voice_sample_2.wav` (~700-900 KB)
- ✓ `voice_sample_3.wav` (~700-900 KB)

---

## Success Indicators

### Console Output (Good)
```
✓ Project created successfully
✓ Consent uploaded successfully
⏳ Waiting for consent validation... (This may take 5-10 minutes)
   Consent Status: NotStarted (elapsed: 10s)
   Consent Status: NotStarted (elapsed: 20s)
   ...
   Consent Status: Succeeded (elapsed: 420s)
✓ Consent validated successfully!
✓ Personal voice creation initiated
⏳ Waiting for voice creation to complete... (This may take 5-15 minutes)
   Status: NotStarted (elapsed: 10s)
   ...
   Status: Succeeded (elapsed: 450s)
✓ Voice creation completed successfully!

============================================================
✓ PERSONAL VOICE CREATED SUCCESSFULLY!
============================================================
🔑 Speaker Profile ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

### Files Created
- ✓ `personal_voice_config.json` exists
- ✓ Contains `speaker_profile_id`

---

## Next Steps After Success

```bash
# Generate speech with your voice
python personal_voice_synthesizer.py

# Option 1: Use default teaching sample
# Option 2: Enter custom text

# Output: MP3 file with your cloned voice!
```

---

## Full Documentation

- [README.md](README.md) - Complete setup guide
- [CONSENT_STATEMENT_OFFICIAL.md](CONSENT_STATEMENT_OFFICIAL.md) - All consent templates
- [TROUBLESHOOTING_SUMMARY.md](TROUBLESHOOTING_SUMMARY.md) - Detailed troubleshooting

---

## Common Commands

```bash
# Check if ffmpeg is installed
ffmpeg -version

# Install ffmpeg (if needed)
sudo apt-get update && sudo apt-get install -y ffmpeg

# Activate Python environment
cd /home/zhangna/speech
source .venv/bin/activate

# Install dependencies
cd PersonalVoice
pip install -r requirements.txt

# Check your Azure credentials
cat .env

# List your WAV files
ls -lh *.wav

# Check audio format
file consent_statment.wav
# Should show: WAVE audio, Microsoft PCM, 16 bit, mono 16000 Hz
```

---

## Remember

1. **Use EXACT consent template** - Don't change any words!
2. **Be patient** - Azure takes 10-20 minutes total
3. **Record in quiet environment** - Better quality = better voice
4. **Use Windows Voice Recorder** - WSL can't access audio devices
5. **Convert to WAV** - Azure needs 16kHz, mono, 16-bit WAV format

---

## Support

- Issues with consent text? → See [CONSENT_STATEMENT_OFFICIAL.md](CONSENT_STATEMENT_OFFICIAL.md)
- Script errors? → See [TROUBLESHOOTING_SUMMARY.md](TROUBLESHOOTING_SUMMARY.md)
- General questions? → See [README.md](README.md)
