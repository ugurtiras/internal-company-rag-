"""Similarity search with mandatory, fail-closed access filtering."""

from dataclasses import dataclass

from src.embeddings.base import Embedder
from src.ingestion.access import AccessScope, allowed_labels
from src.utils.config import Config
from src.vectordb.base import SearchHit, VectorStore


class EmptyQueryError(ValueError):
    """Raised when an empty question reaches retrieval."""


@dataclass(frozen=True)
class RetrievalResult:
    hits: tuple[SearchHit, ...]
    allowed_labels: frozenset[str]


def retrieve(
    question: str,
    scope: AccessScope,
    config: Config,
    store: VectorStore,
    embedder: Embedder,
) -> RetrievalResult:
    """Embed the question and return only chunks the scope is allowed to see.

    Access is enforced twice: the store receives a metadata filter, and the
    hits are filtered again in Python. A store bug or a missing payload field
    therefore cannot leak a restricted document.
    """
    if not question.strip():
        raise EmptyQueryError("question must not be empty")

    labels = allowed_labels(scope)
    wanted = config.retrieval.top_k
    hits = store.search(
        vector=embedder.embed_query(question),
        allowed_labels=labels,
        limit=wanted * 3,
        score_threshold=config.retrieval.score_threshold,
    )

    safe = [hit for hit in hits if hit.access_label in labels]
    return RetrievalResult(hits=tuple(safe[:wanted]), allowed_labels=labels)
