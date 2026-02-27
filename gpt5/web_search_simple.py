"""Tiny GPT-5 Responses API web search sample.

Mirrors the Microsoft Learn example:
https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/web-search?view=foundry-classic
"""
from __future__ import annotations

import argparse
import os

from config import load_config, build_client

DEFAULT_MODEL = os.getenv("AZURE_OPENAI_DEPLOYMENT_ID", "gpt-5")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Call the GPT-5 Responses API with web search enabled (single call demo)."
    )
    parser.add_argument("prompt", help="User request to send to the model.")
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model deployment or name (default: {DEFAULT_MODEL}).",
    )
    args = parser.parse_args()

    client = build_client(load_config())
    if not hasattr(client, "responses"):
        reason = getattr(client, "reason", "client lacks Responses API")
        raise RuntimeError(f"Responses API client required: {reason}")

    response = client.responses.create(
        model=args.model,
        tools=[{"type": "web_search_preview"}],
        input=args.prompt,
    )

    print(response.output_text or "[No output text]")


if __name__ == "__main__":
    main()
