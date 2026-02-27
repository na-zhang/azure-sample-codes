# Changelog - Dragon TTS Voice Sample Generator

## 2024-12-11 - Major Update

### New Features

#### 1. Command-Line Text Input ✓
You can now provide custom text directly as a command-line argument:

```bash
# Before: Only default teaching sample
python dragon_tts_voice_sample.py

# After: Can provide custom text
python dragon_tts_voice_sample.py "Hello world! 大家好！"
python dragon_tts_voice_sample.py "今天我们学习Python。Today we learn Python."
```

#### 2. Output to Current Directory ✓
All generated MP3 files are now saved to the **current directory** instead of a hardcoded path.

**Before:**
```python
# Hardcoded path
output_file = "/home/zhangna/speech/teaching_sample.mp3"
```

**After:**
```python
# Current directory (default)
output_file = "./teaching_sample.mp3"

# Or specify custom folder
tts.generate_teaching_sample(output_folder="/custom/path")
```

### Changes Summary

| Feature | Before | After |
|---------|--------|-------|
| **Default output location** | `/home/zhangna/speech/` | Current directory (`.`) |
| **Custom text input** | Only via Python code | Command-line argument supported |
| **Output folder parameter** | Fixed in code | Configurable parameter |
| **Usage message** | None | Shows tip when no args provided |

### Updated Files

1. **dragon_tts_voice_sample.py**
   - Added `sys` import for command-line arguments
   - Changed default `output_folder` from `/home/zhangna/speech` to `.` (current directory)
   - Updated `generate_teaching_sample()` to use current directory by default
   - Updated `generate_custom_sample()` to accept `output_folder` parameter
   - Enhanced `main()` function to:
     - Accept custom text as command-line arguments
     - Show helpful usage tip when no arguments provided
     - Join all arguments as custom text

2. **example_usage.py**
   - Updated output message to reflect current directory instead of hardcoded path

3. **README.md**
   - Added "Quick Start" section at the top
   - Added "Generate Custom Text from Command Line" section with examples
   - Updated output location documentation
   - Updated usage examples to show new features

### Usage Examples

#### Command Line

```bash
# Default teaching sample
python dragon_tts_voice_sample.py

# Custom simple text
python dragon_tts_voice_sample.py "Hello everyone!"

# Chinese-English mixed
python dragon_tts_voice_sample.py "欢迎大家！Welcome everyone!"

# Multiple sentences
python dragon_tts_voice_sample.py "Today we learn AI. 今天我们学习人工智能。"
```

#### Python Code

```python
from dragon_tts_voice_sample import DragonTTSVoiceSample

tts = DragonTTSVoiceSample()

# Save to current directory (default)
tts.generate_teaching_sample()

# Save to specific folder
tts.generate_teaching_sample(output_folder="/my/custom/path")

# Custom text with custom folder
tts.generate_custom_sample(
    text="Hello world!",
    output_filename="my_audio.mp3",
    output_folder="/my/custom/path"
)
```

### Benefits

1. **Flexibility**: No longer tied to a specific output path
2. **Portability**: Works in any directory on any system
3. **Ease of use**: Quick text-to-speech from command line
4. **Better UX**: Helpful messages guide users

### Breaking Changes

⚠️ **Note:** If you had scripts that relied on files being in `/home/zhangna/speech/`, you'll need to update them to look in the current directory or specify the output folder explicitly.

### Migration Guide

If you have existing code:

**Old code:**
```python
tts = DragonTTSVoiceSample()
tts.generate_teaching_sample()
# File saved to: /home/zhangna/speech/teaching_sample_TIMESTAMP.mp3
```

**New code (backward compatible):**
```python
tts = DragonTTSVoiceSample()
# Save to current directory
tts.generate_teaching_sample()

# Or specify the old path explicitly
tts.generate_teaching_sample(output_folder="/home/zhangna/speech")
```

### Testing

To verify the changes work:

```bash
cd /home/zhangna/speech/pubTTS

# Test 1: Default teaching sample
python dragon_tts_voice_sample.py
# Should create: ./teaching_sample_TIMESTAMP.mp3

# Test 2: Custom text
python dragon_tts_voice_sample.py "Test audio 测试音频"
# Should create: ./custom_sample_TIMESTAMP.mp3

# Test 3: Examples
python example_usage.py
# Should create multiple MP3 files in current directory
```

### Future Enhancements

Possible future improvements:
- [ ] Add `--output` / `-o` flag for explicit output path
- [ ] Add `--voice` / `-v` flag to choose different voices
- [ ] Add `--format` flag for different audio formats (WAV, OGG, etc.)
- [ ] Add `--ssml` flag to enable raw SSML input
- [ ] Add batch processing from text file
- [ ] Add interactive mode for continuous synthesis
