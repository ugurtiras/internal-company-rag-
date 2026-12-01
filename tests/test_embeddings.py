from src.embeddings.hashing import HashingEmbedder


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=False))


def test_dimension_is_configurable() -> None:
    assert HashingEmbedder(64).dimension == 64
    assert len(HashingEmbedder(64).embed_query("merhaba")) == 64


def test_vectors_are_deterministic_and_normalised() -> None:
    embedder = HashingEmbedder(128)
    first = embedder.embed_query("yıllık izin politikası")
    second = embedder.embed_query("yıllık izin politikası")

    assert first == second
    assert abs(dot(first, first) - 1.0) < 1e-9


def test_related_text_scores_higher_than_unrelated_text() -> None:
    embedder = HashingEmbedder(512)
    query = embedder.embed_query("yıllık izin kaç gün")
    related = embedder.embed_documents(["yıllık izin hakkı 16 iş günüdür"])[0]
    unrelated = embedder.embed_documents(["sunucu yedekleme prosedürü"])[0]

    assert dot(query, related) > dot(query, unrelated)


def test_empty_text_returns_zero_vector() -> None:
    assert HashingEmbedder(32).embed_query("   ") == [0.0] * 32
