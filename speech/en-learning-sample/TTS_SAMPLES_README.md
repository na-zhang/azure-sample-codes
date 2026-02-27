# Azure TTS Sample Audio Files

## 📁 Generated Sample Files

### Working Samples (Ready to Use)

1. **tts_10seconds.wav** (~11 seconds, 346 KB)
   - Text: "Hello everyone, welcome to today's English lesson. We will practice pronunciation and improve our speaking skills. Please listen carefully and repeat after me."
   - Voice: en-US-JennyNeural (Female, US English)
   - Format: 16kHz, 16-bit, mono WAV
   - **RECOMMENDED for testing**

2. **tts_sample_10s.wav** (~7 seconds, 208 KB)
   - Text: "Hello everyone, welcome to today's lesson. Let's practice English pronunciation together."
   - Voice: en-US-JennyNeural
   - Format: 16kHz, 16-bit, mono WAV

3. **tts_rest_sample.wav** (~14 seconds, 451 KB)
   - Longer sample with full paragraph
   - Voice: en-US-JennyNeural
   - Format: 16kHz, 16-bit, mono WAV

4. **sample_10s.wav** (10 seconds, 313 KB)
   - Extracted from existing passion_tts.wav
   - Format: 16kHz, 16-bit, mono WAV

## 🛠️ Generation Scripts

### Working Script (REST API - RECOMMENDED)

**generate_tts_rest.py** - Uses Azure Speech REST API
```bash
# Generate with default text
python3 generate_tts_rest.py

# Generate with custom text
python3 generate_tts_rest.py "Your text here" output.wav

# Example
python3 generate_tts_rest.py "How are you today?" test.wav
```

**Why REST API is better:**
- ✅ More reliable connection
- ✅ No SDK timeout issues
- ✅ Simpler error handling
- ✅ Works in restricted networks

### Other Scripts (For Reference)

- **generate_tts_sample.py** - Full-featured SDK version (has timeout issues in current environment)
- **generate_tts_simple.py** - Simplified SDK version (has timeout issues)

## 🧪 Testing the Samples

### Test Pronunciation Assessment (Unscripted Mode)

```bash
python3 pronunciation_assessment.py tts_10seconds.wav
```

### Test with Reference Text (Scripted Mode)

```bash
python3 pronunciation_assessment.py tts_10seconds.wav \
  "Hello everyone, welcome to today's English lesson. We will practice pronunciation and improve our speaking skills. Please listen carefully and repeat after me."
```

### Test with Output to JSON

```bash
python3 pronunciation_assessment.py tts_10seconds.wav \
  --output test_results.json
```

## 📊 Sample Characteristics

All samples are optimized for Azure Speech Pronunciation Assessment:

- **Sample Rate:** 16kHz (required)
- **Bit Depth:** 16-bit (required)
- **Channels:** Mono (required)
- **Format:** WAV/PCM (required)
- **Language:** English (US)
- **Voice:** Neural TTS (high quality)

## 🎯 Recommended Workflow

1. **Generate test audio:**
   ```bash
   python3 generate_tts_rest.py "Your test sentence here" test.wav
   ```

2. **Run pronunciation assessment:**
   ```bash
   python3 pronunciation_assessment.py test.wav "Your test sentence here"
   ```

3. **Review results:**
   - Check pronunciation scores
   - Review word-by-word analysis
   - Examine phoneme-level details

## 🔧 Customization

### Different Voices

Edit generate_tts_rest.py and change the voice parameter:

```python
# Female voices
voice="en-US-JennyNeural"    # US, friendly
voice="en-GB-SoniaNeural"    # UK, professional
voice="en-AU-NatashaNeural"  # Australian

# Male voices
voice="en-US-GuyNeural"      # US, casual
voice="en-GB-RyanNeural"     # UK, formal
```

### Different Speaking Rates

Modify the SSML in generate_tts_rest.py:

```xml
<voice name="en-US-JennyNeural">
    <prosody rate="0.8">     <!-- Slower: 0.5-1.0 -->
        Your text here
    </prosody>
</voice>
```

## 📝 Notes

- The Azure Speech SDK had timeout issues in this environment
- REST API approach is more reliable and recommended
- All samples use neural voices for high-quality, natural speech
- Samples are specifically formatted for pronunciation assessment requirements

## 🆘 Troubleshooting

### Timeout Errors with SDK
**Solution:** Use `generate_tts_rest.py` instead

### Network Issues
**Check:** Azure service status and firewall settings

### Invalid Format Errors
**Ensure:** 16kHz, 16-bit, mono WAV format

## 🔗 Reference

- [Azure TTS REST API Documentation](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/rest-text-to-speech)
- [Neural Voice List](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)
