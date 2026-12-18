"""Model providers. Each returns the model's raw text, which must be the JSON described in prompts.py."""
from __future__ import annotations

from .base import Provider, ProviderError
from .mock import MockProvider


def build(name: str) -> Provider:
    if name == "mock":
        return MockProvider()
    if name.startswith("azure_openai_"):
        from .azure_openai import AzureOpenAIProvider
        return AzureOpenAIProvider(tier=name.removeprefix("azure_openai_"))
    if name.startswith("bedrock_claude_"):
        from .bedrock import BedrockClaudeProvider
        return BedrockClaudeProvider(tier=name.removeprefix("bedrock_claude_"))
    if name.startswith("vertex_gemini_"):
        from .vertex import VertexGeminiProvider
        return VertexGeminiProvider(tier=name.removeprefix("vertex_gemini_"))
    raise ValueError(f"Unknown provider {name!r}")


__all__ = ["Provider", "ProviderError", "build"]
