"""Where claims and policies come from. Swap 'dummy' for 'warehouse' to go to production."""
from __future__ import annotations

import json

from .models import Claim, Policy


class DummySource:
    def __init__(self, settings):
        d = settings.section("data")
        self.claims_path = settings.path(d["claims_path"])
        self.policies_path = settings.path(d["policies_path"])

    def claims(self) -> list[Claim]:
        with open(self.claims_path) as f:
            return [Claim.from_dict(json.loads(line)) for line in f if line.strip()]

    def policies(self) -> dict[str, Policy]:
        return {p["policy_id"]: Policy.from_dict(p) for p in json.loads(self.policies_path.read_text())}


class WarehouseSource:
    """Production adapter. Implement the two methods against your system of record.

    Typical options: a Databricks SQL warehouse, Azure SQL, Synapse or a claims core API.
    Return the same Claim and Policy shapes as DummySource; nothing downstream changes.
    """

    def __init__(self, settings):
        self.settings = settings

    def claims(self) -> list[Claim]:
        raise NotImplementedError("Map your open-claims query to Claim.from_dict here.")

    def policies(self) -> dict[str, Policy]:
        raise NotImplementedError("Map your policy table to Policy.from_dict here.")


def make_source(settings):
    kind = settings.section("data").get("source", "dummy")
    return WarehouseSource(settings) if kind == "warehouse" else DummySource(settings)
