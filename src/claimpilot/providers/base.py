from __future__ import annotations

import os
from typing import Protocol


class ProviderError(RuntimeError):
    """Raised for timeouts, throttling or outages so the router can fall back."""


class Provider(Protocol):
    name: str

    def complete(self, system: str, user: str, context: dict) -> str: ...


def env_model(prefix: str, tier: str) -> str:
    """Model or deployment ids come from env vars such as AZURE_OPENAI_DEPLOYMENT_FAST."""
    key = f"{prefix}_{tier.upper()}"
    value = os.getenv(key)
    if not value:
        raise ProviderError(f"Set {key} to the model or deployment to use for the {tier} tier.")
    return value
