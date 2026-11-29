"""Reranking with a cross-encoder: a slower, more careful second pass over the shortlist.

An embedding model encodes the query and each chunk separately, then compares two vectors.
A cross-encoder reads the query and one chunk together, as a single input, and outputs a
relevance score. Seeing both at once lets it notice that "codes don't arrive" is about SMS,
not the authenticator app. But it has to run once per (query, chunk) pair, so it only
re-orders the first search's top results (RERANK_TOP), never the whole knowledge base.
"""

import hashlib
import statistics
import time
from pathlib import Path
from typing import Protocol

from ticket_triage.config import CACHE_DIR

RERANKER_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"  # English, trained on Bing search queries
RERANK_TOP = 20


class Reranker(Protocol):
    def score(self, query: str, passages: list[str]) -> list[float]: ...


class FastReranker:
    """A fastembed cross-encoder, with an in-memory cache: many configurations shortlist the
    same chunks for the same ticket, and a pair only needs scoring once."""

    def __init__(self, name: str = RERANKER_MODEL, cache_dir: Path = CACHE_DIR):
        self.name = name
        self._cache_dir = cache_dir
        self._model = None
        self._cache: dict[str, float] = {}

    def score(self, query: str, passages: list[str]) -> list[float]:
        keys = [hashlib.sha1(f"{query}\x00{p}".encode()).hexdigest() for p in passages]
        missing = [
            (k, p)
            for k, p in dict(zip(keys, passages, strict=True)).items()
            if k not in self._cache
        ]
        if missing:
            scores = self._load().rerank(query, [p for _, p in missing])
            self._cache.update({k: float(s) for (k, _), s in zip(missing, scores, strict=True)})
        return [self._cache[k] for k in keys]

    def uncached_ms(self, queries: list[str], passages: list[str]) -> float:
        """Milliseconds to score one query against these passages, bypassing the cache."""
        model = self._load()
        times = []
        for q in queries:
            t0 = time.perf_counter()
            list(model.rerank(q, passages))
            times.append(time.perf_counter() - t0)
        return round(statistics.median(times) * 1000, 1)

    def _load(self):
        if self._model is None:
            from fastembed.rerank.cross_encoder import TextCrossEncoder

            self._model = TextCrossEncoder(self.name, cache_dir=str(self._cache_dir / "fastembed"))
        return self._model
