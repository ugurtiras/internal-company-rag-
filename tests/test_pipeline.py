from pathlib import Path

from src.embeddings.hashing import HashingEmbedder
from src.ingestion.access import AccessScope
from src.llm.base import StaticLLM
from src.pipeline import answer_question, index_documents
from src.prompts.templates import NO_ANSWER
from src.utils.config import ChunkingConfig, Config, EmbeddingsConfig, RetrievalConfig
from src.vectordb.memory import MemoryVectorStore

PUBLIC_DOC = """---
doc_id: IK-003
baslik: Yıllık İzin Politikası
departman: İK
erisim: tum_calisanlar
---

# Yıllık İzin Politikası

## İzin hakkı
Çalışanlar bir yılını doldurduktan sonra 16 iş günü yıllık izin kullanabilir.
"""

SECRET_DOC = """---
doc_id: IK-009
baslik: Ücret Bantları
departman: İK
erisim: ik_gizli
---

# Ücret Bantları

## Maaş aralıkları
Kıdemli mühendis maaş bandı aylık 120.000 ile 160.000 TL arasındadır.
"""

BROKEN_DOC = "no front matter here"


def build_config() -> Config:
    return Config(
        chunking=ChunkingConfig(strategy="heading", max_words=120, overlap_words=20),
        embeddings=EmbeddingsConfig(provider="hashing", dimension=256, batch_size=4),
        retrieval=RetrievalConfig(top_k=3),
    )


def write_corpus(tmp_path: Path) -> None:
    (tmp_path / "public.md").write_text(PUBLIC_DOC, encoding="utf-8")
    (tmp_path / "secret.md").write_text(SECRET_DOC, encoding="utf-8")
    (tmp_path / "broken.md").write_text(BROKEN_DOC, encoding="utf-8")


def test_index_reports_documents_chunks_and_rejections(tmp_path: Path) -> None:
    write_corpus(tmp_path)

    report = index_documents(
        build_config(),
        store=MemoryVectorStore(),
        embedder=HashingEmbedder(256),
        raw_dir=tmp_path,
    )

    assert report.documents == 2
    assert report.chunks >= 2
    assert "broken.md" in report.rejected
    assert report.collection.startswith("company_docs_")


def test_answer_only_uses_permitted_sources(tmp_path: Path) -> None:
    write_corpus(tmp_path)
    store, embedder = MemoryVectorStore(), HashingEmbedder(256)
    index_documents(build_config(), store=store, embedder=embedder, raw_dir=tmp_path)
    llm = StaticLLM("Yılda 16 iş günü izin vardır [1].")

    result = answer_question(
        "yıllık izin kaç gün",
        AccessScope(user_id="u1", department="destek"),
        build_config(),
        store=store,
        embedder=embedder,
        llm=llm,
    )

    assert result.answer.startswith("Yılda 16")
    assert result.sources
    assert all(hit.access_label == "tum_calisanlar" for hit in result.sources)
    system_prompt, user_prompt = llm.calls[0]
    assert "KAYNAKLAR" in user_prompt
    assert "Yıllık İzin Politikası" in user_prompt


def test_secret_document_is_visible_only_with_extra_grant(tmp_path: Path) -> None:
    write_corpus(tmp_path)
    store, embedder = MemoryVectorStore(), HashingEmbedder(256)
    index_documents(build_config(), store=store, embedder=embedder, raw_dir=tmp_path)

    def ask(scope: AccessScope) -> set[str]:
        result = answer_question(
            "kıdemli mühendis maaş bandı",
            scope,
            build_config(),
            store=store,
            embedder=embedder,
            llm=StaticLLM(),
        )
        return {hit.doc_id for hit in result.sources}

    assert "IK-009" not in ask(AccessScope(user_id="u1", department="ik"))
    granted = AccessScope(user_id="u1", department="ik", extra_labels=frozenset({"ik_gizli"}))
    assert "IK-009" in ask(granted)


def test_insufficient_evidence_skips_the_llm(tmp_path: Path) -> None:
    (tmp_path / "secret.md").write_text(SECRET_DOC, encoding="utf-8")
    store, embedder = MemoryVectorStore(), HashingEmbedder(256)
    index_documents(build_config(), store=store, embedder=embedder, raw_dir=tmp_path)
    llm = StaticLLM()

    result = answer_question(
        "maaş bandı",
        AccessScope(user_id="u1", department="destek"),
        build_config(),
        store=store,
        embedder=embedder,
        llm=llm,
    )

    assert result.answer == NO_ANSWER
    assert result.sources == ()
    assert llm.calls == []
