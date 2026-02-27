# Azure OpenAI Image Generation Demo

This sample shows how to use the Azure OpenAI Responses API with the built-in `image_generation` tool to perform:

1. Text-to-Image (T2I) - generate a portrait PNG.
2. Image-to-Image (I2I) - restyle the generated PNG.
3. Edit with Mask - targeted edit of the face region.

## Prerequisites

Set these environment variables (can be placed in `gpt_image/.env` or a local `.env`):

```
AZURE_OPENAI_ENDPOINT=https://<your-resource>.openai.azure.com/
AZURE_OPENAI_API_KEY=<your-key>
AZURE_OPENAI_API_VERSION=2024-06-01
AZURE_OPENAI_DEPLOYMENT=<your-gpt-deployment-name>
AZURE_OPENAI_IMAGE_DEPLOYMENT=gpt-image-1.5
```

The script will raise if any are missing.

## Install

Create / activate a virtual environment then install requirements:

```
pip install -r requirements.txt
```

## Run

```
python image_demo.py
```

Outputs will be saved into `output/`.

## Notes

* Uses size 1024x1024 by default.
* Keeps prompts PG-rated and non-sensitive.
* Demonstrates parsing base64 image content from the Responses API tool output.
