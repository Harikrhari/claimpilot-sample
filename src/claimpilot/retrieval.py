"""Policy clause retrieval.

Dev uses a small in-memory TF-IDF index over the markdown wordings, so it runs offline.
Test and prod use Azure AI Search (hybrid keyword + vector) over the same clause schema.
"""

from __future__ import annotations

import math
import os
import re
from collections import Counter
from pathlib import Path

from .models import Clause

TOKEN = re.compile(r"[a-z]+")
STOP = {
    "the",
    "a",
    "an",
    "of",
    "to",
    "and",
    "or",
    "for",
    "in",
    "on",
    "is",
    "be",
    "we",
    "by",
    "our",
    "with",
    "your",
    "you",
    "not",
    "do",
    "are",
    "it",
    "that",
    "this",
    "from",
    "as",
    "at",
}


def _tokens(text: str) -> list[str]:
    return [t for t in TOKEN.findall(text.lower()) if t not in STOP and len(t) > 2]


def parse_wordings(folder: Path) -> dict[str, list[Clause]]:
    """Split each <product>.md file into clauses on '## <ID> <title>' headings."""
    out: dict[str, list[Clause]] = {}
    for f in sorted(folder.glob("*.md")):
        clauses, cur = [], None
        for line in f.read_text().splitlines():
            m = re.match(r"^##\s+([A-Z]+-\d+\.\d+)\s+(.*)$", line)
            if m:
                cur = Clause(m.group(1), m.group(2), "")
                clauses.append(cur)
            elif cur and line.strip():
                cur.text = (cur.text + " " + line.strip()).strip()
        out[f.stem] = clauses
    return out


class LocalRetriever:
    def __init__(self, wordings_dir: Path):
        self.by_product = parse_wordings(wordings_dir)

    def search(self, product: str, query: str, top_k: int = 4) -> list[Clause]:
        clauses = self.by_product.get(product, [])
        docs = [Counter(_tokens(c.title + " " + c.text)) for c in clauses]
        n = len(docs) or 1
        df = Counter(t for d in docs for t in d)
        q = _tokens(query)
        scored = []
        for c, d in zip(clauses, docs):
            s = sum(d[t] * math.log(1 + n / df[t]) for t in q if t in d)
            scored.append(Clause(c.clause_id, c.title, c.text, round(s, 3)))
        scored.sort(key=lambda c: c.score, reverse=True)
        # Always include the reporting-duty clause so late-report reasoning can cite it.
        top = scored[:top_k]
        duty = next((c for c in scored if c.clause_id.endswith("-5.1")), None)
        if duty and duty not in top:
            top.append(duty)
        return top


class AzureSearchRetriever:
    """Hybrid search over an index with fields: clause_id, product, title, text, text_vector."""

    def __init__(self):
        from azure.identity import DefaultAzureCredential  # lazy: only needed in cloud envs
        from azure.search.documents import SearchClient

        self.client = SearchClient(
            endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
            index_name=os.getenv("AZURE_SEARCH_INDEX", "policy-clauses"),
            credential=DefaultAzureCredential(),
        )

    def search(self, product: str, query: str, top_k: int = 4) -> list[Clause]:
        from azure.search.documents.models import VectorizableTextQuery

        results = self.client.search(
            search_text=query,
            vector_queries=[VectorizableTextQuery(text=query, k_nearest_neighbors=top_k, fields="text_vector")],
            filter=f"product eq '{product}'",
            top=top_k,
        )
        return [Clause(r["clause_id"], r["title"], r["text"], r["@search.score"]) for r in results]


def make_retriever(settings) -> LocalRetriever | AzureSearchRetriever:
    cfg = settings.section("retrieval")
    if cfg.get("backend") == "azure_ai_search":
        return AzureSearchRetriever()
    return LocalRetriever(settings.path(settings.section("data")["wordings_dir"]))
