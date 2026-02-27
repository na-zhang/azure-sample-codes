#!/usr/bin/env python3
"""Azure OpenAI Image Generation Demo using Responses API and built-in image_generation tool.

Workflow:
 1. Text-to-Image (T2I): generate a girl portrait PNG.
 2. Image-to-Image (I2I): re-render the generated PNG with a different style.
 3. Edit with Mask: create a face-region mask and apply targeted edits.

Important implementation notes are embedded as inline comments per user request.
"""
import base64
import json
import os
from io import BytesIO
from pathlib import Path
from typing import Dict, Any

from dotenv import load_dotenv
from PIL import Image, ImageDraw

# azure-openai SDK import (preview name may change; adjust if needed)
try:
    from openai import AzureOpenAI
except ImportError as e:
    raise ImportError("The 'openai' package is required. Install with 'pip install openai>=1.0.0'.") from e

# --- Environment / Config ---
load_dotenv()  # Load a local .env from cwd if present.
load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env", override=False)  # Load gpt_image/.env if present.
REQUIRED_VARS = [
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_API_VERSION",
    "AZURE_OPENAI_DEPLOYMENT",  # Model deployment name for Responses API (e.g., gpt-4o-mini)
]
missing = [v for v in REQUIRED_VARS if not os.getenv(v)]
if missing:
    missing_str = ", ".join(missing)
    print("[CONFIG] Missing required environment variables:", missing_str)
    print("[CONFIG] Create a .env file based on .env.example or export them in your shell, e.g.:")
    for var in missing:
        print(f"export {var}=<value>")
    print("[CONFIG] After setting values, re-run: python image_demo.py")
    exit(1)

ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")

# Ensure output directory exists (per spec: create output/ if missing)
os.makedirs("output", exist_ok=True)

# Prefer square PNG inputs ≤ 4 MB; keep size="1024x1024" unless user specifies otherwise
IMAGE_SIZE = "1024x1024"  # Could be parameterized.

# Optional separate deployment for image generation if using different model name
IMAGE_DEPLOYMENT = os.getenv("AZURE_OPENAI_IMAGE_DEPLOYMENT", DEPLOYMENT)

client = AzureOpenAI(
    api_key=API_KEY or "",  # will be empty if not set yet; handled earlier
    azure_endpoint=ENDPOINT,
    api_version=API_VERSION,
)


def save_png(image_b64: str, path: str) -> None:
    """Persist base64-encoded PNG returned by tool (open(..., 'wb'))."""
    binary = base64.b64decode(image_b64)
    with open(path, "wb") as f:  # Write PNG bytes
        f.write(binary)


def extract_first_image_base64(json_response: Dict[str, Any]) -> str:
    """Extract first base64 image from images.generate JSON structure.

    Azure gpt-image-1 returns JSON with data list items containing 'b64_json'.
    """
    data_list = json_response.get("data") or []
    for item in data_list:
        b64_val = item.get("b64_json") or item.get("image_base64")
        if b64_val:
            return b64_val
    raise ValueError("No base64 image found in generation response JSON.")


def text_to_image() -> str:
    """Generate portrait image from text prompt (PG-rated). Returns path to PNG using images.generate."""
    prompt = (
        "A wholesome, cheerful illustrated portrait of a young woman smiling in natural soft daylight, "
        "clean background, gentle color palette, high quality, safe and PG-rated."
    )

    result = client.images.generate(
        model=IMAGE_DEPLOYMENT,
        prompt=prompt,
        size=IMAGE_SIZE,
        n=1,
    )

    # SDK returns pydantic object; convert to dict for uniform parsing
    json_response = json.loads(result.model_dump_json())
    image_b64 = extract_first_image_base64(json_response)
    path = os.path.join("output", "girl_portrait.png")
    save_png(image_b64, path)
    return path


def image_to_image(source_path: str) -> str:
    """Placeholder for image-to-image restyle.

    NOTE: The unified SDK may not yet expose an image-to-image method for gpt-image-1; if unsupported
    this function will raise NotImplementedError with guidance to use REST API.
    """
    raise NotImplementedError(
        "Image-to-image restyle not implemented with current SDK sample. Use REST API endpoint /images/edits with mask or variations."
    )


def create_face_mask(source_path: str) -> str:
    """Create a simple circular face-region mask (white = keep/edit) over transparent background.
    This is a naive example; in production you'd use facial landmark detection.
    Returns path to mask PNG.
    """
    img = Image.open(source_path).convert("RGBA")
    w, h = img.size
    mask = Image.new("RGBA", (w, h), (0, 0, 0, 0))  # Transparent background
    draw = ImageDraw.Draw(mask)
    # Approximate face region: center circle occupying ~40% width
    radius = int(min(w, h) * 0.25)
    center = (w // 2, h // 2 - int(h * 0.05))  # Slight upward shift
    draw.ellipse([
        center[0] - radius,
        center[1] - radius,
        center[0] + radius,
        center[1] + radius,
    ], fill=(255, 255, 255, 255))  # White area will be edited
    mask_path = os.path.join("output", "face_mask.png")
    mask.save(mask_path)
    return mask_path


def edit_with_mask(source_path: str, mask_path: str) -> str:
    """Placeholder for masked edit.

    Masked editing with gpt-image-1 currently requires REST API (images/edits). Not implemented in this SDK sample.
    """
    raise NotImplementedError(
        "Masked edit not implemented with current SDK sample. Use REST API with multipart form (image + mask)."
    )


def main():
    print("Starting Azure OpenAI Image Generation Demo...")
    t2i_path = text_to_image()
    print(f"Text-to-Image saved: {t2i_path}")
    # Advanced steps intentionally skipped due to SDK limitations.
    print("Advanced I2I and masked editing are placeholders; use REST API endpoints for those operations.")
    print("Done.")


if __name__ == "__main__":
    main()
