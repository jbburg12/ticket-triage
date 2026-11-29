"""Hybrid search: combine keyword and meaning rankings with reciprocal rank fusion (RRF).

BM25 scores and cosine similarities are on unrelated scales (0 to ~20 vs -1 to 1), so
adding them directly would let one dominate. RRF ignores the scores and uses only ranks:
each item gets 1 / (k + rank) from every list it appears in, and those are added up.
Something ranked well by both searches beats something ranked first by only one.

k = 60 comes from the original paper (Cormack et al., 2009) and is the usual default. A
larger k flattens the difference between rank 1 and rank 10.
"""

RRF_K = 60


def rrf(rankings: list[list[str]], k: int = RRF_K) -> dict[str, float]:
    """Fused scores for every id in any ranking. Ranks start at 1."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    return scores
