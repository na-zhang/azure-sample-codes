# Azure Speech - Project Management Guide

## View Your Projects

### Quick Command

```bash
cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate
python list_projects_simple.py
```

### What You'll See

The script shows:
- All projects in your Azure Speech account
- Personal Voice projects specifically
- All personal voices created
- Speaker Profile IDs (for speech synthesis)

### Your Current Status

Based on your account:

```
Total Projects: 7
├── Personal Voice Projects: 6
│   ├── teaching_project_20251211_224846 ✓ (Current - Has successful voice)
│   ├── teaching_project_20251211_222853 (Failed/incomplete)
│   ├── teaching_project_20251211_222657 (Failed/incomplete)
│   ├── teaching_project_20251211_221757 (Failed/incomplete)
│   ├── teaching_project_20251211_221515 (Failed/incomplete)
│   └── Default Trial Project
└── Professional Voice Projects: 1
    └── teaching_project_20251211_173904

Personal Voices: 1
└── teaching_voice_20251211_224846 ✓ (Succeeded)
    └── Speaker Profile ID: 79ed9d0f-3b44-49a7-89d1-3c1e1843c7e5
```

## Understanding Your Projects

### Project Types

1. **PersonalVoice** - Quick voice cloning (1 minute of audio)
2. **ProfessionalVoice** - High-quality custom voice (requires more data)

### Project Status

- **None/N/A** - Project created but may not have completed resources
- **Succeeded** - Successfully created
- **Failed** - Failed to create

### Your Working Project

**Current working project:** `teaching_project_20251211_224846`
- **Status**: Has a successful personal voice
- **Voice ID**: `teaching_voice_20251211_224846`
- **Speaker Profile ID**: `79ed9d0f-3b44-49a7-89d1-3c1e1843c7e5`
- **Use this for**: Speech synthesis

The other 4 projects (ending in _222853, _222657, _221757, _221515) are from earlier failed attempts when you encountered timeout/consent issues.

## Clean Up Old Projects

### Why Clean Up?

- Removes clutter from your account
- Keeps only the working project
- Frees up resources

### Safe Cleanup

The cleanup script will:
- ✓ Keep your current working project (`teaching_project_20251211_224846`)
- ✓ Delete old/failed projects
- ✓ Ask for confirmation before deleting
- ✓ Show what will be deleted

### Run Cleanup

```bash
cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate
python cleanup_projects.py
```

**Interactive prompts:**
1. Shows all projects
2. Lists which ones will be deleted
3. Asks for confirmation (type "DELETE")
4. Deletes old projects

### Manual Cleanup via Azure Portal

Alternative: Delete projects manually in Azure Portal

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to your Speech Services resource
3. Go to "Custom Voice" or "Voice Gallery"
4. Select and delete old projects

## Project Details API

### List All Projects

```bash
curl -X GET "https://westus2.api.cognitive.microsoft.com/customvoice/projects?api-version=2024-02-01-preview" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY"
```

### Get Specific Project

```bash
curl -X GET "https://westus2.api.cognitive.microsoft.com/customvoice/projects/PROJECT_ID?api-version=2024-02-01-preview" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY"
```

### Delete Project

```bash
curl -X DELETE "https://westus2.api.cognitive.microsoft.com/customvoice/projects/PROJECT_ID?api-version=2024-02-01-preview" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY"
```

## Using Your Personal Voice

Your Speaker Profile ID for synthesis:
```
79ed9d0f-3b44-49a7-89d1-3c1e1843c7e5
```

This is saved in `personal_voice_config.json` and automatically used by the synthesizer.

### Synthesize Speech

```bash
cd /home/zhangna/speech/PersonalVoice
source ../.venv/bin/activate
python personal_voice_synthesizer.py
```

## Project Cost Information

### Personal Voice

- **Voice Creation**: Free (one-time)
- **Storage**: Free (voice profiles stored indefinitely)
- **Speech Synthesis**: ~$16 per 1M characters

### What Counts as Cost

- ✓ **Speech synthesis** (generating audio) - Charged per character
- ✗ **Project creation** - Free
- ✗ **Voice training** - Free
- ✗ **Storage** - Free

### Your Current Usage

With 7 projects and 1 successful voice:
- **Storage cost**: $0 (free)
- **Project cost**: $0 (free)
- **Synthesis cost**: Only when you generate speech

## Common Tasks

### View Projects
```bash
python list_projects_simple.py
```

### Clean Up Old Projects
```bash
python cleanup_projects.py
```

### Get Detailed Project Info
```bash
python list_projects.py  # More detailed version (requires tabulate)
```

### Check Voice Status
```python
from personal_voice_creator import PersonalVoiceCreator

creator = PersonalVoiceCreator()
status = creator.get_voice_status('teaching_voice_20251211_224846')
print(status)
```

### Check Consent Status
```python
from personal_voice_creator import PersonalVoiceCreator

creator = PersonalVoiceCreator()
status = creator.get_consent_status('consent_20251211_224846')
print(status)
```

## Project Lifecycle

### 1. Create Project
```python
project = creator.create_project(
    project_id="my_project_123",
    project_name="My Voice",
    description="Description"
)
```

### 2. Upload Consent
```python
consent = creator.upload_consent(
    project_id="my_project_123",
    consent_id="consent_123",
    consent_audio_path="/path/to/consent.wav",
    speaker_name="Your Name",
    company_name="Company"
)
```

### 3. Wait for Consent Approval
```python
creator.wait_for_consent_approval("consent_123")
```

### 4. Create Personal Voice
```python
voice = creator.create_personal_voice(
    project_id="my_project_123",
    consent_id="consent_123",
    voice_id="voice_123",
    audio_files=["/path/to/sample1.wav", "/path/to/sample2.wav"]
)
```

### 5. Wait for Voice Training
```python
result = creator.wait_for_completion("voice_123")
speaker_profile_id = result.get('speakerProfileId')
```

### 6. Use for Synthesis
```python
# Save speaker_profile_id to config
# Use personal_voice_synthesizer.py to generate speech
```

## Troubleshooting

### Can't see projects
- Check `AZURE_SPEECH_REGION` is correct (should be `westus2`)
- Verify `AZURE_SPEECH_KEY` is set correctly
- Make sure you're using the right Azure subscription

### Projects show no status
- This is normal - Azure doesn't always show project-level status
- Check the **voices** status instead (Succeeded/Failed)

### Want to delete all and start fresh
1. Run `cleanup_projects.py`
2. Manually delete the working project if needed
3. Run `personal_voice_creator.py` again with new recordings

## Files Reference

| File | Purpose |
|------|---------|
| `list_projects_simple.py` | Simple project listing (no dependencies) |
| `list_projects.py` | Detailed listing with tables (requires tabulate) |
| `cleanup_projects.py` | Interactive cleanup tool |
| `personal_voice_creator.py` | Create new voice profiles |
| `personal_voice_synthesizer.py` | Generate speech with your voice |
| `personal_voice_config.json` | Your current voice configuration |

## Quick Reference

```bash
# View projects
python list_projects_simple.py

# Clean up old projects
python cleanup_projects.py

# Create new voice
python personal_voice_creator.py "YourName" "Company"

# Generate speech
python personal_voice_synthesizer.py

# Check config
cat personal_voice_config.json
```

## Azure Portal Alternative

You can also manage projects via Azure Portal:

1. Go to https://portal.azure.com
2. Find your Speech Services resource
3. Navigate to "Custom Voice" in left sidebar
4. View/manage/delete projects there

**Note:** The portal UI may differ from API results and might not show all details.
