"""Claude on Amazon Bedrock through the Converse API. Used as the warm-standby lane on AWS."""
from __future__ import annotations

import os

from .base import ProviderError, env_model


class BedrockClaudeProvider:
    def __init__(self, tier: str):
        import boto3

        self.name = f"bedrock_claude_{tier}"
        # Set to the Claude model id or inference profile enabled in your AWS account.
        self.model_id = env_model("BEDROCK_MODEL_ID", tier)
        self.client = boto3.client("bedrock-runtime", region_name=os.getenv("AWS_REGION", "us-east-1"))

    def complete(self, system: str, user: str, context: dict) -> str:
        try:
            r = self.client.converse(
                modelId=self.model_id,
                system=[{"text": system}],
                messages=[{"role": "user", "content": [{"text": user}]}],
                inferenceConfig={"temperature": 0, "maxTokens": 1200},
            )
        except Exception as e:
            raise ProviderError(f"{self.name}: {e}") from e
        return "".join(b.get("text", "") for b in r["output"]["message"]["content"])
