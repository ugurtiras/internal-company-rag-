"""In-process vector store used by tests and by the dependency-free demo."""

import math
from collections.abc import Sequence

from src.vectordb.base import ACCESS_LABEL, SearchHit, VectorPoint, VectorStore


class MemoryVectorStore(VectorStore):
    def __init__(self) -> None:
        self._points: dict[str, tuple[list[float], dict]] = {}

    def recreate(self, dimension: int) -> None:
        self._points.clear()

    def upsert(self, points: Sequence[VectorPoint]) -> None:
        for point in points:
            self._points[point.chunk_id] = (point.vector, dict(point.payload))

    def search(
        self,
        vector: list[float],
        allowed_labels: frozenset[str],
        limit: int,
        score_threshold: float = 0.0,
    ) -> list[SearchHit]:
        hits: list[SearchHit] = []
        for chunk_id, (stored, payload) in self._points.items():
            if payload.get(ACCESS_LABEL) not in allowed_labels:
                continue
            score = _cosine(vector, stored)
            if score >= score_threshold:
                hits.append(SearchHit(chunk_id=chunk_id, score=score, payload=dict(payload)))
        hits.sort(key=lambda hit: hit.score, reverse=True)
        return hits[:limit]

    def count(self) -> int:
        return len(self._points)


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if not norm_a or not norm_b:
        return 0.0
    return dot / (norm_a * norm_b)
