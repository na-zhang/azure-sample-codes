"""Minimal GPT-5 Responses API demo that enables the Azure web search tool.

Reference: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/web-search?view=foundry-classic
"""
from __future__ import annotations

import argparse
import os
from typing import Any, Dict, List

from config import load_config, build_client

DEFAULT_MODEL = os.getenv("AZURE_OPENAI_DEPLOYMENT_ID", "gpt-5")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Send a prompt to the GPT-5 Responses API with the web_search_preview tool enabled. "
            "The script mirrors the workflow described in the Azure AI Foundry documentation."
        )
    )
    parser.add_argument(
        "prompt",
        help="User request to ground with real-time web evidence (surround it with quotes when invoking from the shell).",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model deployment or name to use (default: {DEFAULT_MODEL}).",
    )
    parser.add_argument(
        "--country",
        help="Optional two-letter ISO country code to bias web results (for example, US, IN, NL).",
    )
    return parser.parse_args()


def ensure_responses_client(client: Any) -> Any:
    if not hasattr(client, "responses"):
        reason = getattr(client, "reason", "client does not expose the Responses API")
        raise RuntimeError(
            "A valid OpenAI/Azure OpenAI client with Responses API support is required: "
            f"{reason}"
        )
    return client


def response_as_dict(response: Any) -> Dict[str, Any]:
    if hasattr(response, "model_dump"):
        return response.model_dump()
    if hasattr(response, "to_dict"):
        return response.to_dict()
    if isinstance(response, dict):
        return response
    raise TypeError("Unexpected response type; cannot convert to dict")


def extract_answer_text(response: Any) -> str:
    answer = getattr(response, "output_text", None)
    if answer:
        return answer
    payload = response_as_dict(response)
    chunks: List[str] = []
    for item in payload.get("output", []):
        if item.get("type") != "message":
            continue
        for content in item.get("content", []):
            if content.get("type") == "output_text":
                chunks.append(content.get("text", ""))
    return "\n".join(part.strip() for part in chunks if part.strip())


def extract_web_search_calls(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    calls: List[Dict[str, Any]] = []
    for item in payload.get("output", []):
        if item.get("type") == "web_search_call":
            calls.append(item.get("action", {}))
    return calls


def extract_url_citations(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    citations: List[Dict[str, Any]] = []
    for item in payload.get("output", []):
        if item.get("type") != "message":
            continue
        for content in item.get("content", []):
            if content.get("type") != "output_text":
                continue
            for annotation in content.get("annotations", []):
                if annotation.get("type") == "url_citation":
                    citations.append(annotation)
    return citations


def main() -> None:
    args = parse_args()
    cfg = load_config()
    client = ensure_responses_client(build_client(cfg))

    web_search_tool: Dict[str, Any] = {"type": "web_search_preview"}
    if args.country:
        web_search_tool["user_location"] = {"type": "approximate", "country": args.country.upper()}

    response = client.responses.create(
        model=args.model,
        tools=[web_search_tool],
        input=args.prompt,
    )

    answer_text = extract_answer_text(response)
    print("=== Grounded Response ===")
    print(answer_text or "[No text returned]")

    payload = response_as_dict(response)
    search_calls = extract_web_search_calls(payload)
    if search_calls:
        print("\n=== Web Search Calls ===")
        for idx, action in enumerate(search_calls, start=1):
            query = action.get("query") or "<unknown query>"
            called_type = action.get("type", "search")
            domains = ", ".join(action.get("domains", [])) if action.get("domains") else "all domains"
            print(f"{idx}. action={called_type} | query={query} | domains={domains}")

    citations = extract_url_citations(payload)
    if citations:
        print("\n=== Citations ===")
        for idx, citation in enumerate(citations, start=1):
            title = citation.get("title") or citation.get("url") or "Unknown source"
            print(f"{idx}. {title} -> {citation.get('url')}")


if __name__ == "__main__":
    main()
