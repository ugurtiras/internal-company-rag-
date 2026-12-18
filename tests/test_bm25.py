from src.retrieval.bm25 import BM25Index, reciprocal_rank_fusion, tokenize
from src.vectordb.base import ACCESS_LABEL, DOC_ID, TEXT, SearchHit, VectorPoint


def _point(chunk_id: str, text: str, label: str = "tum_calisanlar") -> VectorPoint:
    return VectorPoint(chunk_id, [0.0], {DOC_ID: chunk_id, ACCESS_LABEL: label, TEXT: text})


def test_tokenize_lowercases_turkish_dotted_i_and_truncates():
    assert tokenize("İzin IŞIK", prefix_len=None) == ["izin", "ışık"]
    assert tokenize("izinlerinizi", prefix_len=5) == ["izinl"]


def test_prefix_stemming_matches_inflected_forms():
    index = BM25Index(
        [_point("a", "Yıllık izinler İK Portalı'ndan istenir."), _point("b", "Yedek")]
    )
    hits = index.search("izinlerim", frozenset({"tum_calisanlar"}), limit=5)
    assert [h.chunk_id for h in hits] == ["a"]


def test_rarer_terms_rank_higher():
    index = BM25Index(
        [
            _point("common", "şifre şifre politika"),
            _point("rare", "şifre kilit"),
            _point("other", "şifre bütçe"),
        ]
    )
    hits = index.search("kilit", frozenset({"tum_calisanlar"}), limit=3)
    assert hits[0].chunk_id == "rare"


def test_access_filter_is_applied_before_scoring():
    index = BM25Index(
        [_point("public", "maaş günü"), _point("secret", "maaş bandı maaş", label="ik_gizli")]
    )
    hits = index.search("maaş bandı", frozenset({"tum_calisanlar"}), limit=5)
    assert [h.chunk_id for h in hits] == ["public"]


def test_reciprocal_rank_fusion_rewards_agreement():
    a = [SearchHit("x", 0.9), SearchHit("y", 0.8)]
    b = [SearchHit("y", 10.0), SearchHit("z", 9.0)]
    fused = reciprocal_rank_fusion([a, b], limit=3)
    assert fused[0].chunk_id == "y"
    assert {h.chunk_id for h in fused} == {"x", "y", "z"}
