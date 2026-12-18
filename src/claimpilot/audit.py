"""Append-only audit trail. Stores hashes of inputs, not raw PII."""
from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


class AuditSink:
    def __init__(self, settings):
        cfg = settings.section("audit")
        self.kind = cfg.get("sink", "file")
        self.path = settings.path(cfg.get("path", "out/audit.jsonl")) if self.kind == "file" else cfg.get("path")

    def record(self, claim_id: str, prompt: str, raw_output: str, assessment: dict) -> dict:
        entry = {
            "ts": datetime.now(UTC).isoformat(),
            "claim_id": claim_id,
            "prompt_sha": _sha(prompt),
            "output_sha": _sha(raw_output),
            "model": assessment["model"],
            "recommendation": assessment["recommendation"],
            "human_review": assessment["human_review"],
            "guardrail_notes": assessment["guardrail_notes"],
        }
        line = json.dumps(entry)
        if self.kind == "file":
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "a") as f:
                f.write(line + "\n")
        elif self.kind == "azure_blob":
            self._azure_append(claim_id, line)
        elif self.kind == "s3":
            self._s3_put(claim_id, line)
        return entry

    def _azure_append(self, claim_id: str, line: str) -> None:
        from azure.identity import DefaultAzureCredential
        from azure.storage.blob import BlobServiceClient

        svc = BlobServiceClient(os.environ["AUDIT_BLOB_ACCOUNT_URL"], credential=DefaultAzureCredential())
        day = datetime.now(UTC).strftime("%Y/%m/%d")
        blob = svc.get_blob_client(container=self.path, blob=f"{day}/{claim_id}-{_sha(line)}.json")
        blob.upload_blob(line, overwrite=False)  # container has a time-based immutability policy

    def _s3_put(self, claim_id: str, line: str) -> None:
        import boto3

        day = datetime.now(UTC).strftime("%Y/%m/%d")
        boto3.client("s3").put_object(Bucket=os.environ["AUDIT_BUCKET"],
                                      Key=f"{self.path}/{day}/{claim_id}-{_sha(line)}.json", Body=line.encode())
