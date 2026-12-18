"""Gemini on Vertex AI. Used offline on Google Cloud as an independent evaluator (see eval/)."""
from __future__ import annotations

import os

from .base import ProviderError, env_model


class VertexGeminiProvider:
    def __init__(self, tier: str):
        from google import genai

        self.name = f"vertex_gemini_{tier}"
        self.model = env_model("VERTEX_MODEL", tier)
        self.client = genai.Client(vertexai=True, project=os.environ["GCP_PROJECT"],
                                   location=os.getenv("GCP_REGION", "us-central1"))

    def complete(self, system: str, user: str, context: dict) -> str:
        from google.genai import types

        try:
            r = self.client.models.generate_content(
                model=self.model, contents=user,
                config=types.GenerateContentConfig(system_instruction=system, temperature=0,
                                                   response_mime_type="application/json"),
            )
        except Exception as e:
            raise ProviderError(f"{self.name}: {e}") from e
        return r.text or ""
