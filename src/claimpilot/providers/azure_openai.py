"""Azure OpenAI with Entra ID auth (no API keys). Primary provider inside the regulated perimeter."""
from __future__ import annotations

import os

from .base import ProviderError, env_model


class AzureOpenAIProvider:
    def __init__(self, tier: str):
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        from openai import AzureOpenAI

        self.name = f"azure_openai_{tier}"
        self.deployment = env_model("AZURE_OPENAI_DEPLOYMENT", tier)
        token = get_bearer_token_provider(DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
        self.client = AzureOpenAI(
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            azure_ad_token_provider=token,
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"),
            timeout=float(os.getenv("MODEL_TIMEOUT_SECONDS", "30")),
            max_retries=1,
        )

    def complete(self, system: str, user: str, context: dict) -> str:
        try:
            r = self.client.chat.completions.create(
                model=self.deployment,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                response_format={"type": "json_object"},
                temperature=0,
            )
        except Exception as e:  # network, throttling, content filter
            raise ProviderError(f"{self.name}: {e}") from e
        return r.choices[0].message.content or ""
