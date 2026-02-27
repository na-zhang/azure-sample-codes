"""Token usage tracking utilities.

Uses response metadata if available. For the OpenAI Python SDK v1+, chat completions responses
contain usage fields with prompt, completion, and total token counts.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

@dataclass
class TokenStats:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    def add(self, prompt: int, completion: int, total: Optional[int] = None):
        self.prompt_tokens += prompt
        self.completion_tokens += completion
        self.total_tokens += total if total is not None else (prompt + completion)

    def as_dict(self):
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
        }

GLOBAL_TOKEN_STATS = TokenStats()


def accumulate_from_response(resp):
    """Extract usage info from a response object if present."""
    usage = getattr(resp, "usage", None)
    if not usage:
        return
    prompt = getattr(usage, "prompt_tokens", 0)
    completion = getattr(usage, "completion_tokens", 0)
    total = getattr(usage, "total_tokens", prompt + completion)
    GLOBAL_TOKEN_STATS.add(prompt, completion, total)


def format_stats() -> str:
    return (
        f"Prompt: {GLOBAL_TOKEN_STATS.prompt_tokens} | "
        f"Completion: {GLOBAL_TOKEN_STATS.completion_tokens} | "
        f"Total: {GLOBAL_TOKEN_STATS.total_tokens}"
    )
