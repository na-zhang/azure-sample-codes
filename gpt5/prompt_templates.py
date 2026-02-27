"""Prompt template helpers for GPT-5 demo.

Add or modify system prompts and role-based starter messages here.
"""
from __future__ import annotations
from typing import List, Dict

DEFAULT_SYSTEM_PROMPT = (
    "You are a concise, helpful assistant. Provide clear, direct answers."
)

CREATIVE_SYSTEM_PROMPT = (
    "You are a creative ideation assistant. Offer novel, imaginative suggestions."
)

TECHNICAL_SYSTEM_PROMPT = (
    "You are a senior software engineer. Focus on correctness, edge cases, and best practices."
)

PROMPT_REGISTRY: Dict[str, str] = {
    "default": DEFAULT_SYSTEM_PROMPT,
    "creative": CREATIVE_SYSTEM_PROMPT,
    "technical": TECHNICAL_SYSTEM_PROMPT,
}


def list_templates() -> List[str]:
    return list(PROMPT_REGISTRY.keys())


def get_system_prompt(name: str) -> str:
    return PROMPT_REGISTRY.get(name, DEFAULT_SYSTEM_PROMPT)
