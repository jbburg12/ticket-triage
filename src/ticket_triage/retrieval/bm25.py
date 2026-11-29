"""Okapi BM25, by hand: the classic keyword-search score.

For a query and one document, BM25 adds up a score for every query word that appears in the
document. Each word's score grows with how often it appears in the document (with
diminishing returns, controlled by k1), shrinks for long documents (controlled by b), and
is weighted by how rare the word is across all documents (IDF), so "the" counts for
nothing and "okta" counts for a lot:

    score(q, d) = sum over words w in q of
        idf(w) * tf(w, d) * (k1 + 1) / (tf(w, d) + k1 * (1 - b + b * len(d) / avg_len))

    idf(w) = ln(1 + (N - df(w) + 0.5) / (df(w) + 0.5))

N is the number of documents and df(w) the number containing w. This IDF form (Lucene's)
never goes negative, unlike the original.
"""

import math
import re
from collections import Counter

import numpy as np

# Words too common to say anything about a document. Kept short on purpose: IDF already
# down-weights common words, and this list only saves it the trouble.
STOPWORDS = frozenset(
    "a an and are as at be but by can do for from has have i if in is it its me my no not of "
    "on or our so that the this to was we were what when where which will with you your".split()
)
_WORD = re.compile(r"\w+")  # \w is Unicode-aware, so "não" and "Rechnung" stay whole


def tokenize(text: str) -> list[str]:
    """Lowercase words, minus stopwords, with a light plural strip ("invoices" -> "invoice").

    A real stemmer would also merge "exporting" and "export". This one only strips a
    trailing "s", which catches the most common mismatch and is easy to reason about.
    """
    words = []
    for w in _WORD.findall(text.lower()):
        if w in STOPWORDS:
            continue
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        words.append(w)
    return words


class BM25:
    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(tokenize(d)) for d in documents]
        self.lengths = np.array([sum(tf.values()) for tf in self.tfs], dtype=float)
        self.avg_length = float(self.lengths.mean()) if len(documents) else 0.0
        df = Counter(w for tf in self.tfs for w in tf)
        n = len(documents)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    def scores(self, query: str) -> np.ndarray:
        """One score per document, in document order. Words not in any document score 0."""
        out = np.zeros(len(self.tfs))
        norm = self.k1 * (1 - self.b + self.b * self.lengths / self.avg_length)
        for w in tokenize(query):
            idf = self.idf.get(w)
            if idf is None:
                continue
            tf = np.array([d.get(w, 0) for d in self.tfs], dtype=float)
            out += idf * tf * (self.k1 + 1) / (tf + norm)
        return out
