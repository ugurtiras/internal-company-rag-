import pytest

from src.ingestion.access import AccessScope
from src.retrieval.retriever import EmptyQueryError, retrieve
from src.utils.config import Config, RetrievalConfig
from src.vectordb.base import ACCESS_LABEL, DOC_ID, TEXT, SearchHit, VectorPoint
from src.vectordb.memory import MemoryVectorStore


class FixedEmbedder:
    dimension = 3

    def embed_documents(self, texts):
        return [[1.0, 0.0, 0.0] for _ in texts]

    def embed_query(self, text):
        return [1.0, 0.0, 0.0]


def build_store() -> MemoryVectorStore:
    store = MemoryVectorStore()
    store.upsert(
        [
            _point("public-1", "tum_calisanlar"),
            _point("ik-1", "ik"),
            _point("ik-gizli-1", "ik_gizli"),
            _point("finans-1", "finans"),
        ]
    )
    return store


def _point(chunk_id: str, label: str) -> VectorPoint:
    return VectorPoint(
        chunk_id=chunk_id,
        vector=[1.0, 0.0, 0.0],
        payload={DOC_ID: chunk_id, ACCESS_LABEL: label, TEXT: "metin"},
    )


def config(top_k: int = 5) -> Config:
    return Config(retrieval=RetrievalConfig(top_k=top_k))


def test_ik_user_never_sees_other_departments_or_secret_documents() -> None:
    result = retrieve(
        "izin kaç gün",
        AccessScope(user_id="u1", department="ik"),
        config(),
        build_store(),
        FixedEmbedder(),
    )

    visible = {hit.chunk_id for hit in result.hits}
    assert visible == {"public-1", "ik-1"}
    assert "ik_gizli" not in result.allowed_labels


def test_extra_label_grants_secret_documents() -> None:
    scope = AccessScope(user_id="u1", department="ik", extra_labels=frozenset({"ik_gizli"}))

    result = retrieve("maaş", scope, config(), build_store(), FixedEmbedder())

    assert {hit.chunk_id for hit in result.hits} == {"public-1", "ik-1", "ik-gizli-1"}


class LeakyStore:
    """Simulates a broken backend that ignores the access filter."""

    def __init__(self) -> None:
        self.inner = build_store()

    def recreate(self, dimension: int) -> None:
        self.inner.recreate(dimension)

    def upsert(self, points) -> None:
        self.inner.upsert(points)

    def count(self) -> int:
        return self.inner.count()

    def search(self, vector, allowed_labels, limit, score_threshold=0.0):
        return [
            SearchHit(chunk_id="leak-gizli", score=0.99, payload={"access_label": "ik_gizli"}),
            SearchHit(chunk_id="ok-public", score=0.90, payload={"access_label": "tum_calisanlar"}),
            SearchHit(chunk_id="no-label", score=0.80, payload={}),
        ]


def test_retrieval_filters_again_when_the_store_leaks() -> None:
    result = retrieve(
        "soru",
        AccessScope(user_id="u1", department="destek"),
        config(),
        LeakyStore(),
        FixedEmbedder(),
    )

    assert [hit.chunk_id for hit in result.hits] == ["ok-public"]


def test_top_k_limits_results() -> None:
    result = retrieve(
        "soru",
        AccessScope(user_id="u1", department="ik"),
        config(top_k=1),
        build_store(),
        FixedEmbedder(),
    )

    assert len(result.hits) == 1


def test_empty_question_is_rejected() -> None:
    with pytest.raises(EmptyQueryError):
        retrieve(
            "   ",
            AccessScope(user_id="u1", department="ik"),
            config(),
            build_store(),
            FixedEmbedder(),
        )
