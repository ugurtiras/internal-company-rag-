"""BM25 lexical retrieval, used as a non-neural baseline and for hybrid search.

Turkish is agglutinative ("izin", "iznini", "izinler"), so exact-token matching
misses many inflected forms. Tokens are optionally truncated to a fixed prefix
length (F5 stemming: the first 5 letters), a simple and well-known baseline for
Turkish information retrieval.

Access control is applied before scoring, exactly like the vector stores:
chunks whose label is not allowed are never candidates.
"""

import math
import re
from collections import Counter
from collections.abc import Sequence

from src.vectordb.base import ACCESS_LABEL, SearchHit, VectorPoint

TOKEN_RE = re.compile(r"\w+", re.UNICODE)
_TR_LOWER = str.maketrans({"İ": "i", "I": "ı"})


def tokenize(text: str, prefix_len: int | None = 5) -> list[str]:
    """Turkish-aware lowercase tokens, optionally cut to prefix_len characters."""
    tokens = TOKEN_RE.findall(text.translate(_TR_LOWER).lower())
    if prefix_len:
        tokens = [token[:prefix_len] for token in tokens]
    return tokens


class BM25Index:
    def __init__(
        self,
        points: Sequence[VectorPoint],
        text_key: str = "text",
        k1: float = 1.5,
        b: float = 0.75,
        prefix_len: int | None = 5,
    ) -> None:
        self.k1 = k1
        self.b = b
        self.prefix_len = prefix_len
        self._points = list(points)
        self._tfs = [Counter(tokenize(p.payload.get(text_key, ""), prefix_len)) for p in points]
        self._lengths = [sum(tf.values()) for tf in self._tfs]
        self._avg_len = (sum(self._lengths) / len(self._lengths)) if self._lengths else 0.0
        df: Counter[str] = Counter()
        for tf in self._tfs:
            df.update(tf.keys())
        n = len(self._points)
        self._idf = {term: math.log(1 + (n - f + 0.5) / (f + 0.5)) for term, f in df.items()}

    def search(self, query: str, allowed_labels: frozenset[str], limit: int) -> list[SearchHit]:
        terms = tokenize(query, self.prefix_len)
        scored: list[tuple[float, int]] = []
        for index, point in enumerate(self._points):
            if point.payload.get(ACCESS_LABEL) not in allowed_labels:
                continue
            score = self._score(terms, index)
            if score > 0:
                scored.append((score, index))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            SearchHit(self._points[i].chunk_id, score, dict(self._points[i].payload))
            for score, i in scored[:limit]
        ]

    def _score(self, terms: list[str], index: int) -> float:
        tf = self._tfs[index]
        norm = self.k1 * (1 - self.b + self.b * self._lengths[index] / (self._avg_len or 1.0))
        score = 0.0
        for term in terms:
            freq = tf.get(term, 0)
            if freq:
                score += self._idf[term] * freq * (self.k1 + 1) / (freq + norm)
        return score


def reciprocal_rank_fusion(
    rankings: Sequence[Sequence[SearchHit]], limit: int, k: int = 60
) -> list[SearchHit]:
    """Merge ranked lists with RRF (Cormack et al., 2009): score = sum 1/(k + rank)."""
    scores: dict[str, float] = {}
    hits: dict[str, SearchHit] = {}
    for ranking in rankings:
        for rank, hit in enumerate(ranking, start=1):
            scores[hit.chunk_id] = scores.get(hit.chunk_id, 0.0) + 1.0 / (k + rank)
            hits.setdefault(hit.chunk_id, hit)
    ordered = sorted(scores, key=scores.__getitem__, reverse=True)[:limit]
    return [SearchHit(cid, scores[cid], hits[cid].payload) for cid in ordered]
