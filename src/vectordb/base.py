"""Vector store interface shared by the Qdrant and in-memory backends."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Protocol

# Payload keys. Retrieval filters on ACCESS_LABEL, everything else is for citations.
DOC_ID = "doc_id"
TITLE = "title"
DEPARTMENT = "department"
ACCESS_LABEL = "access_label"
SECTION = "section"
CHUNK_INDEX = "chunk_index"
TEXT = "text"


@dataclass(frozen=True)
class VectorPoint:
    chunk_id: str
    vector: list[float]
    payload: dict


@dataclass(frozen=True)
class SearchHit:
    chunk_id: str
    score: float
    payload: dict = field(default_factory=dict)

    @property
    def doc_id(self) -> str:
        return str(self.payload.get(DOC_ID, ""))

    @property
    def access_label(self) -> str:
        return str(self.payload.get(ACCESS_LABEL, ""))


class VectorStore(Protocol):
    def recreate(self, dimension: int) -> None:
        """Drop existing data and create an empty collection."""

    def upsert(self, points: Sequence[VectorPoint]) -> None: ...

    def search(
        self,
        vector: list[float],
        allowed_labels: frozenset[str],
        limit: int,
        score_threshold: float = 0.0,
    ) -> list[SearchHit]:
        """Return hits whose access_label is in allowed_labels, best first."""

    def count(self) -> int: ...
