"""End-to-end pipeline: index a directory, answer a question with citations."""

import logging
from dataclasses import dataclass, field
from pathlib import Path

from src.chunking.chunker import Chunk, chunk_document
from src.embeddings import create_embedder
from src.embeddings.base import Embedder
from src.ingestion.access import AccessScope
from src.ingestion.document import Document
from src.ingestion.loader import load_directory
from src.llm import create_llm
from src.llm.base import LLM
from src.prompts.templates import NO_ANSWER, SYSTEM_PROMPT, build_user_prompt
from src.retrieval.retriever import retrieve
from src.utils.config import Config, collection_name
from src.vectordb import VectorPoint, create_store
from src.vectordb.base import (
    ACCESS_LABEL,
    CHUNK_INDEX,
    DEPARTMENT,
    DOC_ID,
    SECTION,
    TEXT,
    TITLE,
    SearchHit,
    VectorStore,
)

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class IndexReport:
    documents: int
    chunks: int
    rejected: dict[str, str] = field(default_factory=dict)
    unsupported: list[str] = field(default_factory=list)
    collection: str = ""


@dataclass(frozen=True)
class Answer:
    answer: str
    sources: tuple[SearchHit, ...] = ()
    allowed_labels: frozenset[str] = frozenset()


def build_points(
    documents: list[Document],
    config: Config,
    embedder: Embedder,
) -> list[VectorPoint]:
    """Chunk every document and embed the chunks in batches."""
    chunks: list[tuple[Chunk, Document]] = []
    for document in documents:
        chunks.extend((chunk, document) for chunk in chunk_document(document, config.chunking))
    if not chunks:
        return []

    vectors = _embed_in_batches([chunk.text for chunk, _ in chunks], embedder, config)
    points: list[VectorPoint] = []
    for (chunk, document), vector in zip(chunks, vectors, strict=False):
        points.append(
            VectorPoint(
                chunk_id=chunk.chunk_id,
                vector=vector,
                payload={
                    DOC_ID: document.doc_id,
                    TITLE: document.title,
                    DEPARTMENT: document.department,
                    ACCESS_LABEL: document.access_label,
                    SECTION: chunk.section,
                    CHUNK_INDEX: chunk.index,
                    TEXT: chunk.text,
                },
            )
        )
    return points


def index_documents(
    config: Config,
    store: VectorStore | None = None,
    embedder: Embedder | None = None,
    raw_dir: Path | str | None = None,
) -> IndexReport:
    """(Re)build the vector collection from the raw document directory."""
    embedder = embedder or create_embedder(config)
    store = store or create_store(config)
    directory = Path(raw_dir or config.ingestion.raw_dir)

    report = load_directory(directory)
    points = build_points(report.documents, config, embedder)

    store.recreate(embedder.dimension)
    for start in range(0, len(points), config.embeddings.batch_size):
        store.upsert(points[start : start + config.embeddings.batch_size])

    log.info(
        "indexed %d documents into %d chunks (%s)",
        len(report.documents),
        len(points),
        collection_name(config),
    )
    return IndexReport(
        documents=len(report.documents),
        chunks=len(points),
        rejected=dict(report.rejected),
        unsupported=list(report.unsupported),
        collection=collection_name(config),
    )


def answer_question(
    question: str,
    scope: AccessScope,
    config: Config,
    store: VectorStore | None = None,
    embedder: Embedder | None = None,
    llm: LLM | None = None,
) -> Answer:
    """Retrieve with the user's access scope, then answer strictly from sources."""
    embedder = embedder or create_embedder(config)
    store = store or create_store(config)
    result = retrieve(question, scope, config, store, embedder)

    if not result.hits:
        log.info("no permitted chunks for question from %s", scope.user_id)
        return Answer(answer=NO_ANSWER, allowed_labels=result.allowed_labels)

    llm = llm or create_llm(config)
    user_prompt = build_user_prompt(question, result.hits, config.llm.max_context_chars)
    return Answer(
        answer=llm.generate(SYSTEM_PROMPT, user_prompt),
        sources=result.hits,
        allowed_labels=result.allowed_labels,
    )


def _embed_in_batches(texts: list[str], embedder: Embedder, config: Config) -> list[list[float]]:
    batch_size = config.embeddings.batch_size
    vectors: list[list[float]] = []
    for start in range(0, len(texts), batch_size):
        vectors.extend(embedder.embed_documents(texts[start : start + batch_size]))
    return vectors
