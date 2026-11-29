"""Dense (meaning-based) search: embed texts as vectors, rank by cosine similarity.

An embedding model maps a text to a fixed-length vector so that texts with similar
meanings land close together, even when they share no words ("can't log in" and "sign-in
fails"). Search is then: embed the query, compare it with every chunk vector, sort. With a
few hundred chunks, a numpy matrix product does that in microseconds; a vector database
only earns its keep at hundreds of thousands of vectors.

Models run locally through fastembed (ONNX on the CPU). Unit tests use a fake embedder
instead (tests/test_retrieval.py), so they need no download.
"""

import hashlib
import statistics
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np

from ticket_triage.config import CACHE_DIR


@dataclass(frozen=True)
class ModelSpec:
    key: str  # short name used in configs and reports
    name: str  # fastembed / Hugging Face model name
    # Some models are trained with instructions in front of the query or the passage, and
    # quietly do worse without them. fastembed doesn't add them, so we do.
    query_prefix: str
    passage_prefix: str
    max_tokens: int  # longer inputs are cut off: the model never sees the rest
    languages: str


MODELS = {
    "en": ModelSpec(
        key="en",
        name="BAAI/bge-small-en-v1.5",
        # From the model card: v1.5 works without it, but it's recommended for short
        # queries against passages.
        query_prefix="Represent this sentence for searching relevant passages: ",
        passage_prefix="",
        max_tokens=512,
        languages="English",
    ),
    "multi": ModelSpec(
        key="multi",
        name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        query_prefix="",  # trained without prefixes
        passage_prefix="",
        # Short. Whole articles get cut to roughly their first 100 words.
        max_tokens=128,
        languages="~50 languages",
    ),
}


class Embedder(Protocol):
    key: str

    def embed_queries(self, texts: list[str]) -> np.ndarray: ...

    def embed_passages(self, texts: list[str]) -> np.ndarray: ...


def normalize(vectors: np.ndarray) -> np.ndarray:
    """Unit length, so a dot product is the cosine similarity."""
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(norms == 0, 1, norms)


class FastEmbedder:
    """A fastembed model with the right prefixes, and a disk cache of every vector it makes.

    The cache is keyed by model and exact input text, so changing a chunk re-embeds only
    that chunk, and rerunning the eval costs no model time at all.
    """

    def __init__(self, spec: ModelSpec, cache_dir: Path = CACHE_DIR):
        self.spec, self.key = spec, spec.key
        self._model = None
        self._cache_dir = cache_dir
        self._cache_path = cache_dir / "embeddings" / f"{spec.key}.npz"
        self._cache: dict[str, np.ndarray] | None = None

    def embed_queries(self, texts: list[str]) -> np.ndarray:
        return self._embed([self.spec.query_prefix + t for t in texts])

    def embed_passages(self, texts: list[str]) -> np.ndarray:
        return self._embed([self.spec.passage_prefix + t for t in texts])

    def uncached_ms(self, queries: list[str]) -> float:
        """Milliseconds to embed one query, bypassing the cache (median of the given ones)."""
        model = self._load_model()
        times = []
        for q in queries:
            t0 = time.perf_counter()
            list(model.embed([self.spec.query_prefix + q]))
            times.append(time.perf_counter() - t0)
        return round(statistics.median(times) * 1000, 1)

    def _embed(self, texts: list[str]) -> np.ndarray:
        cache = self._load_cache()
        keys = [hashlib.sha1(t.encode("utf-8")).hexdigest() for t in texts]
        missing = [(k, t) for k, t in dict(zip(keys, texts, strict=True)).items() if k not in cache]
        if missing:
            vectors = list(self._load_model().embed([t for _, t in missing]))
            cache.update(
                {
                    k: np.asarray(v, dtype=np.float32)
                    for (k, _), v in zip(missing, vectors, strict=True)
                }
            )
            self._save_cache()
        return normalize(np.stack([cache[k] for k in keys]))

    def _load_model(self):
        if self._model is None:
            from fastembed import TextEmbedding  # slow import; only when actually needed

            self._model = TextEmbedding(
                self.spec.name, cache_dir=str(self._cache_dir / "fastembed")
            )
        return self._model

    def _load_cache(self) -> dict[str, np.ndarray]:
        if self._cache is None:
            self._cache = {}
            if self._cache_path.exists():
                with np.load(self._cache_path) as data:
                    self._cache = {k: data[k] for k in data.files}
        return self._cache

    def _save_cache(self) -> None:
        self._cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._cache_path.with_name(self._cache_path.stem + ".tmp.npz")
        np.savez(tmp, **self._cache)
        tmp.replace(self._cache_path)


class DenseIndex:
    def __init__(self, embedder: Embedder, texts: list[str]):
        self.embedder = embedder
        self.vectors = embedder.embed_passages(texts)

    def scores(self, query_vector: np.ndarray) -> np.ndarray:
        """Cosine similarity of the query with every chunk, in chunk order."""
        return self.vectors @ query_vector
