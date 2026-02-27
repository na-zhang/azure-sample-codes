## Speech Tools

Python utilities for regenerating tightly aligned speech using Azure Cognitive Services. The workflow is:

1. Use `azure_strict_asr.py` to transcribe an audio file and capture word-level timestamps.
2. Feed the transcript into `azure_strict_tts.py` to synthesize a new track that reuses the original timing (including ≥1 s pauses) and can optionally apply an Azure Neural TTS speaking style/emotion.

Both scripts live in this directory and share the same dependencies.

### Requirements

- Python 3.9+
- `pip install -r requirements.txt`
- Azure Speech resource with a valid key and region
- FFmpeg available on the system path (required by `pydub` for most formats)

Set the following environment variables or pass the corresponding CLI flags:

```bash
export AZURE_SPEECH_KEY="your-key"
export AZURE_SPEECH_REGION="your-region"
export VOICE_NAME="en-US-JennyNeural"      # optional default for TTS
export VOICE_EMOTION="excited"             # optional default speaking style
```

### azure_strict_asr.py

Strict transcription that keeps the exact timing of every recognized word.

```
python azure_strict_asr.py \
  --input 51monkey_passion.m4a \
  --output transcript.json \
  --language en-US \
  --chunk-seconds 45 \
  --log-level INFO
```

Key options:

- `--input/-i`: Source audio (wav/mp3/m4a/etc.).
- `--output/-o`: Destination JSON (schema consumed by the TTS script).
- `--language/-l`: BCP‑47 locale for recognition.
- `--chunk-seconds/-c`: Maximum chunk size sent to Azure; keep ≤60 s to avoid throttling.
- `--key/--region`: Override env vars per run.

The resulting `transcript.json` contains:

- `text`: best-effort full transcript.
- `words[]`: `text`, `start_ms`, `end_ms`, `duration_ms`, `confidence`.
- `duration_ms`: total audio length; used to size the synthetic timeline.

### azure_strict_tts.py

Rebuilds audio from the transcript while respecting each word’s timestamp and long pauses. Segments are split when gaps ≥ `--pause-threshold` milliseconds occur. Begins are aligned to `start_ms` and tails are trimmed/padded (no time-stretch) so `end_ms` matches as well.

```
python azure_strict_tts.py \
  --transcript transcript.json \
  --output strict_tts.wav \
  --voice en-US-JennyNeural \
  --emotion excited \
  --pause-threshold 1000 \
  --sample-rate 48000 \
  --log-level INFO
```

Notable flags:

- `--transcript/-t`: Path to the JSON from the ASR step.
- `--voice/-v`: Azure Neural TTS voice to synthesize with.
- `--emotion/-e`: Optional speaking style (e.g., `excited`, `cheerful`). When set, the script emits SSML with `<mstts:express-as>`; otherwise it calls plain text synthesis.
- `--pause-threshold`: Silence (ms) that triggers a new segment; default 1000 to keep ≥1 s pauses intact.
- `--sample-rate/-r`: Output WAV sample rate (16 k, 24 k, or 48 k).

The script overlays each synthesized segment on a silent base timeline sized to `duration_ms` from the transcript, so the final WAV mirrors the source timing and can drop back into any downstream pipeline expecting the original timestamps.

### Recommended Workflow

1. Record or collect the source audio (`input.wav`).
2. Run `azure_strict_asr.py` to produce `transcript.json`.
3. Review/edit the transcript text or timestamps if needed.
4. Run `azure_strict_tts.py` to generate the aligned TTS track (`strict_tts.wav`).
5. Compare against the original audio for QA.

### Troubleshooting

- `azure-cognitiveservices-speech is not installed`: rerun `pip install -r requirements.txt`.
- Missing credentials: ensure `AZURE_SPEECH_KEY`/`AZURE_SPEECH_REGION` are exported or pass `--key/--region`.
- Voice sounds clipped: lower `--sample-rate` to match your playback pipeline or adjust `--pause-threshold` for coarser segmentation.
- Emotion style ignored: verify the chosen voice supports the requested style per Azure Neural TTS docs.
