"""Configuration and client factory for GPT-5 demo.

Loads environment variables and creates either a standard OpenAI client or an Azure OpenAI client
(using the unified openai SDK pattern). Falls back to a DryClient that raises informative errors
when credentials are missing, allowing the CLI to start for demonstration purposes.
"""
from __future__ import annotations
import os
from dataclasses import dataclass
from typing import Optional
try:
    from dotenv import load_dotenv  # type: ignore
except ImportError:  # pragma: no cover
    def load_dotenv():  # fallback noop
        return None

try:
    import openai  # type: ignore
except ImportError:  # pragma: no cover
    openai = None  # type: ignore

load_dotenv()

@dataclass
class AppConfig:
    # Standard OpenAI
    openai_api_key: Optional[str] = None
    openai_api_base: Optional[str] = None
    # Azure OpenAI
    azure_api_key: Optional[str] = None
    azure_endpoint: Optional[str] = None
    azure_deployment_id: Optional[str] = None
    azure_api_version: Optional[str] = None

    @property
    def use_azure(self) -> bool:
        return bool(self.azure_endpoint and self.azure_api_key and self.azure_deployment_id)


def load_config() -> AppConfig:
    return AppConfig(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_api_base=os.getenv("OPENAI_API_BASE"),
        azure_api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        azure_deployment_id=os.getenv("AZURE_OPENAI_DEPLOYMENT_ID"),
        azure_api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    )


class DryClient:
    """Placeholder client used when credentials are missing.

    Provides a minimal chain: client.chat.completions.create(...)
    so the main chat loop can run and produce an informative error message.
    """

    class _Completions:
        def __init__(self, reason: str):
            self.reason = reason

        def create(self, *_, **__):  # signature mimic
            raise RuntimeError(f"No valid OpenAI/Azure credentials: {self.reason}")

    class _Chat:
        def __init__(self, reason: str):
            self.completions = DryClient._Completions(reason)

    def __init__(self, reason: str):
        self.reason = reason
        self.chat = DryClient._Chat(reason)


def build_client(cfg: AppConfig):
    if openai is None:
        return DryClient("openai package not installed")

    if cfg.use_azure:
        # Configure for Azure OpenAI
        from openai import AzureOpenAI  # type: ignore
        return AzureOpenAI(
            api_key=cfg.azure_api_key,
            api_version=cfg.azure_api_version or "2024-08-01-preview",
            azure_endpoint=cfg.azure_endpoint,
            azure_deployment=cfg.azure_deployment_id,
        )
    else:
        if not cfg.openai_api_key:
            return DryClient("OPENAI_API_KEY missing and Azure not configured")
        from openai import OpenAI  # type: ignore
        return OpenAI(
            api_key=cfg.openai_api_key,
            base_url=cfg.openai_api_base or None,
        )
