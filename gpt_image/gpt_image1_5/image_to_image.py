#!/usr/bin/env python3
"""
Image-to-Image demo for GPT Image 1.5 (or compatible image model).

This uses the Images "edit" endpoint to transform an existing image according
to a new prompt (i.e., image-conditioned generation).

Prereqs:
  - pip install openai
  - export AZURE_OPENAI_ENDPOINT="https://<your-resource>.openai.azure.com/"
  - export AZURE_OPENAI_API_KEY="..."
  - export AZURE_OPENAI_API_VERSION="2025-04-01-preview"
  - (optional) export AZURE_OPENAI_IMAGE_DEPLOYMENT="gpt-image-1.5"
"""

from __future__ import annotations

import base64
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


def _require_openai():
    try:
        import openai  # type: ignore
        from openai import AzureOpenAI  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("Missing dependency: pip install openai>=1.0.0") from exc
    return openai, AzureOpenAI


def _parse_image_size(raw: str, default: str = "1024") -> str:
    value = (raw or "").strip() or default
    if re.fullmatch(r"\d{3,4}", value):
        return f"{int(value)}x{int(value)}"
    if re.fullmatch(r"\d{3,4}x\d{3,4}", value):
        return value
    raise ValueError('image_size must be like "1024" or "1024x1024"')


def _extract_b64_png(result) -> str:
    data = getattr(result, "data", None) or []
    if data and getattr(data[0], "b64_json", None):
        return data[0].b64_json
    as_dict = result.model_dump() if hasattr(result, "model_dump") else {}
    for item in as_dict.get("data", []) or []:
        b64 = item.get("b64_json")
        if b64:
            return b64
    raise ValueError("No base64 image found in response.")


def _prompt_input(label: str, default: Optional[str] = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or (default or "")


def _strip_inline_comment(value: str) -> str:
    in_single = False
    in_double = False
    for idx, ch in enumerate(value):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or value[idx - 1].isspace():
                return value[:idx].rstrip()
    return value.strip()


def _maybe_load_env_file(path: Path) -> None:
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if not key or key in os.environ:
            continue
        value = _strip_inline_comment(value.strip())
        if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
            value = value[1:-1]
        if value == "":
            continue
        os.environ[key] = value


def _load_env() -> None:
    here = Path(__file__).resolve().parent
    for candidate in (Path.cwd() / ".env", here / ".env", here.parent / ".env"):
        _maybe_load_env_file(candidate)


def main() -> int:
    _load_env()

    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION")
    api_key = os.getenv("AZURE_OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not azure_endpoint or not api_version:
        print("Missing Azure config: AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_VERSION.", file=sys.stderr)
        return 2
    if not api_key:
        print("Missing Azure API key: AZURE_OPENAI_API_KEY (or OPENAI_API_KEY).", file=sys.stderr)
        return 2

    base_image_path = Path(_prompt_input("base_image_path", "")).expanduser()
    if not base_image_path.is_file():
        print(f"base_image_path not found: {base_image_path}", file=sys.stderr)
        return 2

    default_prompt = "Restyle this image as a watercolor illustration with soft pastel colors."
    prompt = _prompt_input("prompt", default_prompt)

    while True:
        try:
            image_size = _parse_image_size(_prompt_input("image_size (e.g., 512 or 1024x1024)", "1024"))
            break
        except ValueError as e:
            print(f"Invalid image_size: {e}")

    model = os.getenv("AZURE_OPENAI_IMAGE_DEPLOYMENT") or os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1.5")

    openai, AzureOpenAI = _require_openai()
    client = AzureOpenAI(api_key=api_key, azure_endpoint=azure_endpoint, api_version=api_version)

    with base_image_path.open("rb") as f:
        try:
            result = client.images.edit(
                model=model,
                image=f,
                prompt=prompt,
                size=image_size,
            )
        except openai.AuthenticationError as exc:
            print("Authentication failed: check OPENAI_API_KEY.", file=sys.stderr)
            print(str(exc), file=sys.stderr)
            return 2
        except openai.APIConnectionError as exc:
            print("Connection error: unable to reach the API endpoint.", file=sys.stderr)
            print("Common causes:", file=sys.stderr)
            print("- No internet route (VPN/firewall/sandboxed environment)", file=sys.stderr)
            print("- Proxy required (set HTTPS_PROXY/HTTP_PROXY/ALL_PROXY)", file=sys.stderr)
            print("- Wrong endpoint/version (AZURE_OPENAI_ENDPOINT / AZURE_OPENAI_API_VERSION)", file=sys.stderr)
            print(str(exc), file=sys.stderr)
            return 3
        except openai.APIStatusError as exc:
            print(f"API error (status={exc.status_code}).", file=sys.stderr)
            print(str(exc), file=sys.stderr)
            return 5

    output_dir = Path(__file__).resolve().parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"i2i_{ts}.png"
    output_path.write_bytes(base64.b64decode(_extract_b64_png(result)))

    print(f"Saved: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
