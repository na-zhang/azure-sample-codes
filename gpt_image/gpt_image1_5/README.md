# GPT Image 1.5 Demo (Python)

Two tiny, standalone scripts demonstrating:

- Text-to-Image: `text_to_image.py`
- Image-to-Image: `image_to_image.py`

## Setup

Install the only dependency:

```bash
pip install -r requirements.txt
```

Option A: copy `gpt_image/.env.example` to `gpt_image/.env` and fill in values (scripts auto-load it).

Option B: export variables in your shell:

```bash
export AZURE_OPENAI_ENDPOINT="https://<your-resource>.openai.azure.com/"
export AZURE_OPENAI_API_KEY="..."
export AZURE_OPENAI_API_VERSION="2025-04-01-preview"
```

Optional: override the Azure image deployment name (defaults to `gpt-image-1.5`):

```bash
export AZURE_OPENAI_IMAGE_DEPLOYMENT="gpt-image-1.5"
```

## Run

```bash
python text_to_image.py
python image_to_image.py
```

Outputs are written to `gpt_image/gpt_image1_5/output/`.

## Troubleshooting

If you see `Network is unreachable` / `openai.APIConnectionError`, your machine (or sandbox) cannot reach the API endpoint.

- Verify you have outbound internet/VPN connectivity.
- If your network requires a proxy, set `HTTPS_PROXY` / `HTTP_PROXY` (and optionally `NO_PROXY`).
- If you see auth errors, re-check `AZURE_OPENAI_API_KEY`.
- If you see 404/400 errors, re-check `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION`, and your deployment name `AZURE_OPENAI_IMAGE_DEPLOYMENT`.
