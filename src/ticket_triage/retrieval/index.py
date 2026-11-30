"""Retrieval configurations, and a retriever that runs one.

A configuration is one choice of chunking, search and (for dense or hybrid search) model,
with or without the reranker: 30 in all (SPEC-retrieval.md §6). The retriever searches
chunks but answers in articles: each article takes the rank of its best chunk.
"""

from dataclasses import dataclass
from itertools import product

import numpy as np

from ticket_triage.retrieval.bm25 import BM25
from ticket_triage.retrieval.chunking import CHUNKERS, Chunk, chunk_all
from ticket_triage.retrieval.dense import MODELS, DenseIndex, Embedder
from ticket_triage.retrieval.hybrid import rrf
from ticket_triage.retrieval.kb import Article
from ticket_triage.retrieval.rerank import RERANK_TOP, Reranker

SEARCHES = ("bm25", "dense", "hybrid")


@dataclass(frozen=True)
class Config:
    chunking: str
    search: str
    model: str | None = None  # dense and hybrid only
    rerank: bool = False

    def __post_init__(self):
        if self.chunking not in CHUNKERS:
            raise ValueError(f"unknown chunking {self.chunking!r}; choose from {list(CHUNKERS)}")
        if self.search not in SEARCHES:
            raise ValueError(f"unknown search {self.search!r}; choose from {SEARCHES}")
        if (self.search == "bm25") != (self.model is None):
            raise ValueError("bm25 takes no model; dense and hybrid need one")
        if self.model is not None and self.model not in MODELS:
            raise ValueError(f"unknown model {self.model!r}; choose from {list(MODELS)}")

    @property
    def name(self) -> str:
        """e.g. 'heading/hybrid-multi/rerank'."""
        search = self.search + (f"-{self.model}" if self.model else "")
        return f"{self.chunking}/{search}" + ("/rerank" if self.rerank else "")

    @classmethod
    def parse(cls, name: str) -> "Config":
        parts = name.split("/")
        search, _, model = parts[1].partition("-")
        return cls(parts[0], search, model or None, rerank=parts[2:] == ["rerank"])


def all_configs() -> list[Config]:
    searches = [("bm25", None)] + [(s, m) for s in ("dense", "hybrid") for m in MODELS]
    return [
        Config(chunking, search, model, rerank)
        for chunking, (search, model), rerank in product(CHUNKERS, searches, (False, True))
    ]


@dataclass(frozen=True)
class Hit:
    rank: int  # 1-based, among articles
    article_id: str
    score: float  # of the article's best chunk; the scale depends on the search
    chunk: Chunk


class Retriever:
    def __init__(
        self,
        config: Config,
        chunks: list[Chunk],
        *,
        bm25: BM25 | None = None,
        dense: DenseIndex | None = None,
        reranker: Reranker | None = None,
    ):
        self.config, self.chunks = config, chunks
        self.bm25, self.dense, self.reranker = bm25, dense, reranker

    def search(self, query: str, k: int = 5) -> list[Hit]:
        ranked = self._rank_chunks(query)
        if self.config.rerank:
            ranked = self._rerank(query, ranked[:RERANK_TOP])
        hits: list[Hit] = []
        seen: set[str] = set()
        for i, score in ranked:
            chunk = self.chunks[i]
            if chunk.article_id in seen:
                continue
            seen.add(chunk.article_id)
            hits.append(Hit(len(hits) + 1, chunk.article_id, score, chunk))
            if len(hits) == k:
                break
        return hits

    def _rank_chunks(self, query: str) -> list[tuple[int, float]]:
        """(chunk index, score), best first."""
        if self.config.search == "bm25":
            return _sorted(self.bm25.scores(query), drop_zero=True)
        dense = _sorted(self.dense.scores(self.dense.embedder.embed_queries([query])[0]))
        if self.config.search == "dense":
            return dense
        keyword = _sorted(self.bm25.scores(query), drop_zero=True)
        fused = rrf([[i for i, _ in keyword], [i for i, _ in dense]])
        return sorted(fused.items(), key=lambda item: (-item[1], item[0]))

    def _rerank(self, query: str, shortlist: list[tuple[int, float]]) -> list[tuple[int, float]]:
        scores = self.reranker.score(query, [self.chunks[i].text for i, _ in shortlist])
        rescored = [(i, s) for (i, _), s in zip(shortlist, scores, strict=True)]
        return sorted(rescored, key=lambda item: (-item[1], item[0]))


def _sorted(scores: np.ndarray, drop_zero: bool = False) -> list[tuple[int, float]]:
    """Chunk indices by score, best first; ties keep chunk order. BM25 drops zero scores:
    a chunk sharing no word with the query wasn't found, whatever its position."""
    order = np.argsort(-scores, kind="stable")
    return [(int(i), float(scores[i])) for i in order if not (drop_zero and scores[i] <= 0)]


class Indexes:
    """Builds each piece once and shares it between configurations: the 30 configurations
    need only 3 chunkings, 3 BM25 indexes and 6 sets of chunk vectors."""

    def __init__(
        self,
        articles: dict[str, Article],
        embedders: dict[str, Embedder],
        reranker: Reranker | None = None,
    ):
        self.articles, self.embedders, self.reranker = articles, embedders, reranker
        self._chunks: dict[str, list[Chunk]] = {}
        self._bm25: dict[str, BM25] = {}
        self._dense: dict[tuple[str, str], DenseIndex] = {}

    def chunks(self, chunking: str) -> list[Chunk]:
        if chunking not in self._chunks:
            self._chunks[chunking] = chunk_all(self.articles, chunking)
        return self._chunks[chunking]

    def bm25(self, chunking: str) -> BM25:
        if chunking not in self._bm25:
            self._bm25[chunking] = BM25([c.text for c in self.chunks(chunking)])
        return self._bm25[chunking]

    def dense(self, chunking: str, model: str) -> DenseIndex:
        if (chunking, model) not in self._dense:
            texts = [c.text for c in self.chunks(chunking)]
            self._dense[(chunking, model)] = DenseIndex(self.embedders[model], texts)
        return self._dense[(chunking, model)]

    def retriever(self, config: Config) -> Retriever:
        if config.rerank and self.reranker is None:
            raise ValueError(f"{config.name} needs a reranker")
        return Retriever(
            config,
            self.chunks(config.chunking),
            bm25=self.bm25(config.chunking) if config.search != "dense" else None,
            dense=self.dense(config.chunking, config.model) if config.model else None,
            reranker=self.reranker,
        )


def real_indexes(configs: list[Config]) -> Indexes:
    """Indexes with the real local models that these configurations need (loaded lazily,
    vectors cached on disk). Tests build Indexes with fakes instead."""
    from ticket_triage.retrieval.dense import FastEmbedder
    from ticket_triage.retrieval.kb import load_articles
    from ticket_triage.retrieval.rerank import FastReranker

    needed = {c.model for c in configs if c.model}
    return Indexes(
        load_articles(),
        {m: FastEmbedder(MODELS[m]) for m in needed},
        FastReranker() if any(c.rerank for c in configs) else None,
    )
