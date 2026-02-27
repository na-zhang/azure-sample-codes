# Batch ASR (Azure Speech-to-text)

This demo uses the **Azure Speech-to-text Batch Transcription REST API** to convert an **HTTP/HTTPS audio URL** into text.

## Setup

1. Ensure your root `/home/zhangna/.env` has:

```dotenv
AZURE_SPEECH_KEY=your_key
AZURE_SPEECH_REGION=eastus
# Optional overrides:
# AZURE_SPEECH_ENDPOINT=https://eastus.api.cognitive.microsoft.com
# AZURE_SPEECH_BATCH_API_VERSION=v3.1
```

2. Install dependencies:

```bash
pip install -r speech/BatchASR/requirements.txt
```

## Run

```bash
python speech/BatchASR/batch_asr_demo.py \
  --audio-url "https://<public-or-sas-url-to-audio-file>" \
  --language "en-US"
```

Notes:
- The URL must be accessible by Azure (Blob SAS URL is typical).
- Outputs are written to `speech/BatchASR/outputs/` (job info, file list, downloaded JSON, and `transcript.txt`).
