"""Load settings from config/<APP_ENV>.toml. Secrets come from environment variables only."""
from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    env: str
    raw: dict

    def section(self, name: str) -> dict:
        return self.raw.get(name, {})

    def path(self, value: str) -> Path:
        p = Path(value)
        return p if p.is_absolute() else ROOT / p


def load_settings(env: str | None = None) -> Settings:
    env = env or os.getenv("APP_ENV", "dev")
    cfg_file = Path(os.getenv("CLAIMPILOT_CONFIG", ROOT / "config" / f"{env}.toml"))
    with open(cfg_file, "rb") as f:
        raw = tomllib.load(f)
    return Settings(env=raw.get("env", env), raw=raw)
