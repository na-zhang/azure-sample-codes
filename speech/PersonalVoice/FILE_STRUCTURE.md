# Personal Voice - File Structure

## Overview

All Personal Voice files are organized in the `PersonalVoice/` folder for easy management.

## Complete File Structure

```
/home/zhangna/speech/
├── README.md                           # Main speech folder overview
├── .venv/                              # Shared Python virtual environment
│
└── PersonalVoice/                      # ← All Personal Voice files here
    │
    ├── 📄 Documentation
    │   ├── README.md                   # Complete setup guide
    │   ├── QUICKSTART.md               # Quick start reference
    │   ├── TROUBLESHOOTING_SUMMARY.md  # Troubleshooting guide
    │   ├── CONSENT_STATEMENT_OFFICIAL.md # Official consent templates
    │   └── FILE_STRUCTURE.md           # This file
    │
    ├── 🐍 Python Scripts
    │   ├── personal_voice_creator.py      # Main creator script
    │   ├── personal_voice_recorder.py     # Audio recorder (for reference)
    │   ├── personal_voice_synthesizer.py  # Speech synthesis
    │   └── personal_voice_sdk_synthesizer.py # SDK-based synthesizer
    │
    ├── ⚙️ Configuration
    │   ├── .env                        # Azure credentials (you create this)
    │   ├── requirements.txt            # Python dependencies
    │   └── personal_voice_config.json  # Your voice config (auto-generated)
    │
    └── 🎤 Audio Files
        ├── consent_statment.wav        # Your consent recording
        ├── voice_sample_1.wav          # Voice sample 1
        ├── voice_sample_2.wav          # Voice sample 2 (optional)
        ├── voice_sample_3.wav          # Voice sample 3 (optional)
        └── [generated MP3 files]       # Synthesized speech output
```

## File Descriptions

### Documentation Files

| File | Purpose | When to Read |
|------|---------|--------------|
| **README.md** | Complete setup guide with all details | First time setup |
| **QUICKSTART.md** | Quick reference for common tasks | Quick lookup |
| **TROUBLESHOOTING_SUMMARY.md** | Detailed troubleshooting guide | When errors occur |
| **CONSENT_STATEMENT_OFFICIAL.md** | Official Azure consent templates | Before recording |
| **FILE_STRUCTURE.md** | This file - folder organization | Understanding structure |

### Python Scripts

| File | Purpose | When to Use |
|------|---------|-------------|
| **personal_voice_creator.py** | Create voice profile from audio samples | After recording audio |
| **personal_voice_recorder.py** | Record audio in WSL (not recommended) | Reference only |
| **personal_voice_synthesizer.py** | Generate speech with your voice | After voice is created |
| **personal_voice_sdk_synthesizer.py** | SDK-based speech synthesis | Alternative synthesizer |

### Configuration Files

| File | Purpose | Required |
|------|---------|----------|
| **.env** | Azure credentials (KEY, REGION) | ✓ Yes |
| **requirements.txt** | Python package dependencies | ✓ Yes |
| **personal_voice_config.json** | Your voice profile ID | Auto-generated |

### Audio Files

| File | Format | Duration | Required |
|------|--------|----------|----------|
| **consent_statment.wav** | 16kHz mono WAV | 15-20s | ✓ Yes |
| **voice_sample_1.wav** | 16kHz mono WAV | 30s | ✓ Yes |
| **voice_sample_2.wav** | 16kHz mono WAV | 30s | Optional |
| **voice_sample_3.wav** | 16kHz mono WAV | 30s | Optional |

**Note:** Minimum 1 voice sample required, but 3+ samples improve quality.

## Workflow & File Usage

### 1. Initial Setup
```bash
cd /home/zhangna/speech/PersonalVoice

# Create .env file (you do this manually)
# Install dependencies
pip install -r requirements.txt
```

**Files involved:**
- `.env` (you create)
- `requirements.txt` (provided)

### 2. Recording (Windows)
Use Windows Voice Recorder to record audio, then copy to PersonalVoice folder.

**Reference:**
- `CONSENT_STATEMENT_OFFICIAL.md` (read before recording)
- `QUICKSTART.md` (recording instructions)

### 3. Audio Conversion
```bash
# Convert M4A to WAV
ffmpeg -i consent.m4a -ar 16000 -ac 1 -sample_fmt s16 consent_statment.wav
ffmpeg -i sample1.m4a -ar 16000 -ac 1 -sample_fmt s16 voice_sample_1.wav
# etc.
```

**Files created:**
- `consent_statment.wav`
- `voice_sample_1.wav`
- `voice_sample_2.wav` (optional)
- `voice_sample_3.wav` (optional)

### 4. Voice Profile Creation
```bash
python personal_voice_creator.py "YourName" "CompanyName"
```

**Files used:**
- `personal_voice_creator.py` (script)
- `.env` (credentials)
- `consent_statment.wav` (input)
- `voice_sample_*.wav` (input)

**Files created:**
- `personal_voice_config.json` (auto-generated)

### 5. Speech Synthesis
```bash
python personal_voice_synthesizer.py
```

**Files used:**
- `personal_voice_synthesizer.py` (script)
- `.env` (credentials)
- `personal_voice_config.json` (your voice ID)

**Files created:**
- `teaching_sample_personal_[timestamp].mp3`
- `personal_voice_output_[timestamp].mp3`

## Important Notes

### Don't Delete
- ✓ `.env` - Contains your Azure credentials
- ✓ `personal_voice_config.json` - Contains your voice profile ID
- ✓ `*.wav` files - Your training data (can recreate profile if needed)

### Can Delete
- Generated MP3 files (output, can be regenerated)
- M4A files (after conversion to WAV)

### Git Ignored (if using version control)
- `.env` (contains secrets)
- `*.wav` (large binary files)
- `*.m4a` (large binary files)
- `*.mp3` (generated output)
- `personal_voice_config.json` (contains IDs)

## Path References

### Absolute Paths
```bash
# Main folder
/home/zhangna/speech/

# PersonalVoice folder
/home/zhangna/speech/PersonalVoice/

# Virtual environment
/home/zhangna/speech/.venv/
```

### From Windows (File Explorer)
```
# PersonalVoice folder from Windows
\\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice

# Copy audio files here
\\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice\consent.m4a
\\wsl.localhost\Ubuntu\home\zhangna\speech\PersonalVoice\sample1.m4a
```

### Relative Paths (from PersonalVoice folder)
```bash
cd /home/zhangna/speech/PersonalVoice

# Access virtual environment
source ../.venv/bin/activate

# Run scripts
python personal_voice_creator.py
python personal_voice_synthesizer.py
```

## Size Estimates

| Item | Typical Size |
|------|-------------|
| Documentation (5 MD files) | ~30 KB |
| Python scripts (4 files) | ~35 KB |
| Configuration files | ~1 KB |
| consent_statment.wav | ~300-500 KB |
| voice_sample_*.wav (each) | ~700-900 KB |
| Generated MP3 (each) | ~500-1000 KB |
| **Total (without output)** | ~3-4 MB |

## Quick Navigation

```bash
# Go to PersonalVoice folder
cd /home/zhangna/speech/PersonalVoice

# Activate environment
source ../.venv/bin/activate

# List all files
ls -lah

# List only documentation
ls -lh *.md

# List only Python scripts
ls -lh *.py

# List only audio files
ls -lh *.wav *.mp3 2>/dev/null

# View configuration
cat personal_voice_config.json
```

## Backup Recommendations

### Essential Files to Back Up
1. `.env` (Azure credentials)
2. `personal_voice_config.json` (voice profile ID)
3. `*.wav` files (your training data)

### Optional but Recommended
4. Documentation files (if you made customizations)
5. Python scripts (if you made modifications)

### Not Needed
- Generated MP3 files (can be regenerated)
- M4A files (temporary, after conversion)
- `__pycache__/` (Python cache)

## Related Documentation

- [../README.md](../README.md) - Main speech folder overview
- [README.md](README.md) - Complete Personal Voice setup guide
- [QUICKSTART.md](QUICKSTART.md) - Quick start reference
- [TROUBLESHOOTING_SUMMARY.md](TROUBLESHOOTING_SUMMARY.md) - Troubleshooting
- [CONSENT_STATEMENT_OFFICIAL.md](CONSENT_STATEMENT_OFFICIAL.md) - Consent templates
