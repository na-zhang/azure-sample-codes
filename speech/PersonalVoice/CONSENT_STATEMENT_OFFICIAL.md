# Azure Personal Voice - Official Consent Statement

## IMPORTANT: You must record the EXACT official consent statement

The consent audio you previously recorded does NOT match Azure's required template, which is why it failed with "AudioAndScriptNotMatch" error.

## Official zh-CN (Chinese Simplified) Consent Statement

You must speak this EXACT text (replace [填入你的姓名] with your name and [填入公司名称] with company name):

```
我（填入你的姓名）确认我的声音将会被（填入公司名称）使用于创建合成版本语音。
```

### English Translation
"I (state your name) confirm that my voice will be used by (state company name) to create a synthetic version voice."

### Example Recording
If your name is "张娜" (Zhang Na) and company is "个人" (Personal), you would say:

```
我张娜确认我的声音将会被个人使用于创建合成版本语音。
```

## Recording Requirements

1. **Duration**: 15-20 seconds
2. **Format**: 16kHz, mono, 16-bit WAV
3. **Content**: Must be the EXACT official template above
4. **Quality**: Clear, quiet environment
5. **Language**: The locale you specify (zh-CN) must match the spoken language

## What Went Wrong Before

Your previous consent statement was:
```
"我，[您的姓名]，知晓并同意使用我的声音样本来创建
和使用我的个人AI语音副本，用于教学和演示目的。"
```

This is NOT the official Azure template, which is why Azure rejected it with "AudioAndScriptNotMatch" error.

## How to Fix

### Option 1: Record New Consent (Recommended)
Run the updated recorder:
```bash
source .venv/bin/activate
python personal_voice_recorder.py
```

The recorder has been updated with the correct official consent statement.

### Option 2: Use English Consent Instead
If you're more comfortable with English, you can use locale "en-US" with this statement:
```
I [state your first and last name] am aware that recordings of my voice will be used by [state the name of the company] to create and use a synthetic version of my voice.
```

## Sources
- [Add user consent to the personal voice project - Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-create-consent)
- [Azure Personal Voice Overview](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-overview)
- [Consent Statement Templates (GitHub)](https://github.com/Azure-Samples/Cognitive-Speech-TTS/blob/master/CustomVoice/script/verbal-statement-all-locales.txt)
