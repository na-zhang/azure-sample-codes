# Troubleshooting Summary - Personal Voice Creation

## Issue: Timeout During Voice Creation

### What Happened

You encountered timeout errors when running `personal_voice_creator.py`. The script timed out during:
1. Consent validation (5 minutes timeout, but took ~7 minutes)
2. Voice creation (5 minutes timeout, but took ~7 minutes)

### Root Cause Analysis

**The timeouts were too short for Azure's processing time.**

Azure Personal Voice processing typically takes:
- **Consent Validation**: 5-10 minutes
- **Voice Training**: 5-15 minutes

The original code had:
- `wait_for_consent_approval(timeout=300)` → 5 minutes
- `wait_for_completion(timeout=300)` → 5 minutes

But Azure actually needed:
- **Consent**: ~7 minutes (from 14:48:52 to 14:55:34)
- **Voice Training**: ~7 minutes (from 14:57:06 to 15:03:51)

### Why the First Attempt Failed

Your first consent recording failed with **"AudioAndScriptNotMatch"** error because you used a custom consent statement instead of Azure's official template:

**Your custom text:**
```
我，[您的姓名]，知晓并同意使用我的声音样本来创建
和使用我的个人AI语音副本，用于教学和演示目的。
```

**Azure's official zh-CN template:**
```
我（填入你的姓名）确认我的声音将会被（填入公司名称）使用于创建合成版本语音。
```

Azure's speech recognition validates that the audio matches their exact official template. Custom consent text won't work.

### Fixes Applied

1. **Updated personal_voice_recorder.py** with the correct official Azure consent statement
2. **Increased timeouts in personal_voice_creator.py**:
   - Consent validation: 300s → **600s** (10 minutes)
   - Voice training: 300s → **900s** (15 minutes)
3. **Added elapsed time display** to show progress
4. **Improved error messages** to show failure reasons from Azure

### Final Result - SUCCESS! ✓

Your personal voice was successfully created with:

- **Speaker Profile ID**: `79ed9d0f-3b44-49a7-89d1-3c1e1843c7e5`
- **Project ID**: `teaching_project_20251211_224846`
- **Consent ID**: `consent_20251211_224846` (Status: Succeeded)
- **Voice ID**: `teaching_voice_20251211_224846` (Status: Succeeded)
- **Region**: westus2

Configuration saved to: `personal_voice_config.json`

## Timeline of Events

| Time | Event | Duration |
|------|-------|----------|
| 14:48:52 | Consent uploaded | - |
| 14:48:52 - 14:55:34 | Consent validation | ~7 min |
| 14:57:06 | Voice training started | - |
| 14:57:06 - 15:03:51 | Voice training | ~7 min |
| 15:03:51 | ✓ Voice creation completed | Total: ~15 min |

## Key Learnings

1. **Use official consent templates only** - Azure validates audio against their exact templates
2. **Be patient with Azure processing** - Both consent and voice training take 5-15 minutes
3. **Check status manually if timeout occurs** - Use `get_consent_status()` or `get_voice_status()`
4. **Recording quality matters** - The second consent recording passed because it matched the template

## Common Issues

### 1. "AudioAndScriptNotMatch" Error

**Symptoms**: Consent validation fails immediately with this error.

**Cause**: The recorded audio doesn't match Azure's official consent template.

**Solution**:
- Use the **EXACT** official template from CONSENT_STATEMENT_OFFICIAL.md
- Don't add extra words or change the wording
- Make sure the locale (zh-CN or en-US) matches the language you spoke

### 2. Timeout Errors

**Symptoms**: Script times out while waiting for consent or voice validation.

**Cause**: Azure processing takes longer than the script timeout.

**Solution**:
- Wait patiently - the updated script now waits up to 10-15 minutes
- If it still times out, the processing might still succeed in the background
- Check status manually using the consent_id or voice_id

### 3. "NotStarted" Status Stuck

**Symptoms**: Status remains "NotStarted" for many minutes.

**Cause**: Azure queues are processing your request.

**Solution**:
- Keep waiting - Azure can take 5-15 minutes to process
- The status will eventually change to "Succeeded" or "Failed"
- Don't restart the script - it won't speed things up

### 4. WSL Audio Recording Issues

**Symptoms**: Cannot record audio in WSL.

**Cause**: WSL doesn't have direct access to Windows audio devices.

**Solution**:
- Use Windows Voice Recorder to record audio
- Copy M4A files to WSL folder
- Convert to WAV using ffmpeg
- See README.md for detailed instructions

## How to Check Status Manually

If the script times out, you can check the status manually:

```bash
cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate

# Check consent status
python -c "
from personal_voice_creator import PersonalVoiceCreator
import json
creator = PersonalVoiceCreator()
result = creator.get_consent_status('consent_20251211_224846')
print(json.dumps(result, indent=2))
"

# Check voice status
python -c "
from personal_voice_creator import PersonalVoiceCreator
import json
creator = PersonalVoiceCreator()
result = creator.get_voice_status('teaching_voice_20251211_224846')
print(json.dumps(result, indent=2))
"
```

Replace the IDs with your actual consent_id and voice_id from the script output.

## Next Steps

Once your voice is successfully created:

```bash
cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate
python personal_voice_synthesizer.py
```

Your Speaker Profile ID will be automatically loaded from `personal_voice_config.json`.

## Reference Files

- **README.md** - Main setup guide
- **CONSENT_STATEMENT_OFFICIAL.md** - Official Azure consent templates
- **personal_voice_config.json** - Your voice configuration
- **personal_voice_creator.py** - Creator script with fixed timeouts
- **personal_voice_recorder.py** - Recorder with official consent text

## Additional Resources

- [Azure Personal Voice Documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-overview)
- [Consent Requirements](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-create-consent)
- [API Reference](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-create-voice)
