from src.chunking.chunker import chunk_document
from src.ingestion.document import Document
from src.utils.config import ChunkingConfig


def make_document(text: str) -> Document:
    return Document(
        doc_id="IK-001",
        title="Test Belgesi",
        department="İK",
        access_label="ik",
        text=text,
    )


def test_heading_chunks_do_not_cross_sections() -> None:
    text = "## Birinci\n\n" + "alpha " * 50 + "\n\n## İkinci\n\n" + "beta " * 50
    chunks = chunk_document(make_document(text), ChunkingConfig(max_words=180))

    assert [chunk.section for chunk in chunks] == ["Birinci", "İkinci"]
    assert "alpha" in chunks[0].text and "beta" not in chunks[0].text
    assert "beta" in chunks[1].text and "alpha" not in chunks[1].text


def test_long_paragraph_is_split_with_overlap() -> None:
    words = [f"w{i}" for i in range(300)]
    chunks = chunk_document(
        make_document(" ".join(words)), ChunkingConfig(max_words=100, overlap_words=20)
    )

    assert len(chunks) >= 3
    assert len(chunks[0].text.split()) == 100
    # The second window starts 80 words after the first one (100 - 20 overlap).
    assert chunks[1].text.split()[0] == "w80"


def test_tiny_trailing_chunk_is_merged() -> None:
    text = "## Bölüm\n\n" + "dolu " * 178 + "\n\nkısa bir kuyruk"
    chunks = chunk_document(make_document(text), ChunkingConfig(max_words=180, min_words=25))

    assert len(chunks) == 1
    assert "kuyruk" in chunks[0].text


def test_chunk_ids_are_stable_and_ordered() -> None:
    text = "## A\n\nalpha\n\n## B\n\nbeta"
    first = chunk_document(make_document(text), ChunkingConfig())
    second = chunk_document(make_document(text), ChunkingConfig())

    assert [chunk.chunk_id for chunk in first] == ["IK-001#000", "IK-001#001"]
    assert first == second


def test_empty_document_produces_no_chunks() -> None:
    assert chunk_document(make_document("   \n\n "), ChunkingConfig()) == []


def test_fixed_strategy_produces_sliding_windows() -> None:
    text = " ".join(f"w{i}" for i in range(250))
    config = ChunkingConfig(strategy="fixed", max_words=100, overlap_words=10)
    chunks = chunk_document(make_document(text), config)

    assert len(chunks) == 3
    assert chunks[0].text.split()[0] == "w0"
    assert chunks[1].text.split()[0] == "w90"
    assert chunks[0].section == ""
