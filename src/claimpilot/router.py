"""Pick a task tier per claim, then try providers in order with fallback across clouds."""
from __future__ import annotations

import logging

from .providers import ProviderError, build

log = logging.getLogger("claimpilot.router")


def choose_task(amount: float, risk: float) -> str:
    """Cheap, fast model for simple low-risk claims; reasoning model for the rest."""
    return "decision" if amount > 1000 or risk >= 0.25 else "triage"


class Router:
    def __init__(self, routes: dict[str, list[str]]):
        self.routes = routes
        self._cache: dict[str, object] = {}

    def _provider(self, name: str):
        if name not in self._cache:
            self._cache[name] = build(name)
        return self._cache[name]

    def complete(self, task: str, system: str, user: str, context: dict) -> tuple[str, str]:
        errors = []
        for name in self.routes[task]:
            try:
                return self._provider(name).complete(system, user, context), name
            except (ProviderError, ImportError, KeyError) as e:
                log.warning("provider %s failed, falling back: %s", name, e)
                errors.append(f"{name}: {e}")
        raise ProviderError("All providers failed: " + " | ".join(errors))
