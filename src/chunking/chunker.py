"""Split validated documents into retrievable chunks.

Two strategies live here:

* ``heading`` (default): markdown sections are kept intact, so a chunk never
  spans two topics. Long sections are packed paragraph by paragraph.
* ``fixed``: sliding word windows over the whole document, used as a baseline
  in chunking experiments.
"""

import re
from dataclasses import dataclass

from src.ingestion.document import Document
from src.utils.config import ChunkingConfig

HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")


@dataclass(frozen=True)
class Chunk:
    doc_id: str
    index: int
    section: str
    text: str

    @property
    def chunk_id(self) -> str:
        """Stable id: doc_id + position. Re-indexing the same file keeps ids stable."""
        return f"{self.doc_id}#{self.index:03d}"


@dataclass(frozen=True)
class _Section:
    heading: str
    body: str


def chunk_document(document: Document, config: ChunkingConfig) -> list[Chunk]:
    """Return the chunks of one document. Empty documents produce no chunks."""
    if config.strategy == "fixed":
        pieces = _fixed_chunks(document.text, config.max_words, config.overlap_words)
        return [Chunk(document.doc_id, i, "", text) for i, text in enumerate(pieces)]

    chunks: list[Chunk] = []
    for section in _split_sections(document.text):
        bodies = _pack_section(section.body, config)
        for body in bodies:
            text = f"{section.heading}\n\n{body}".strip() if section.heading else body
            chunks.append(Chunk(document.doc_id, len(chunks), section.heading, text))
    return chunks


def _split_sections(text: str) -> list[_Section]:
    """Group markdown lines under their heading."""
    sections: list[_Section] = []
    heading = ""
    lines: list[str] = []

    for line in text.splitlines():
        match = HEADING.match(line)
        if match:
            sections.append(_Section(heading, "\n".join(lines).strip()))
            heading = match.group(2).strip()
            lines = []
        else:
            lines.append(line)
    sections.append(_Section(heading, "\n".join(lines).strip()))
    return [s for s in sections if _word_count(s.body) > 0]


def _pack_section(body: str, config: ChunkingConfig) -> list[str]:
    """Pack paragraphs into chunks of at most max_words, merging tiny leftovers."""
    blocks = [_normalize(block) for block in re.split(r"\n\s*\n", body)]
    blocks = [block for block in blocks if block]

    chunks: list[str] = []
    current: list[str] = []
    current_words = 0

    for block in blocks:
        words = _word_count(block)
        if words > config.max_words:
            if current:
                chunks.append("\n\n".join(current))
                current, current_words = [], 0
            chunks.extend(_split_long_block(block, config))
            continue
        if current and current_words + words > config.max_words:
            chunks.append("\n\n".join(current))
            current, current_words = [], 0
        current.append(block)
        current_words += words

    if current:
        chunks.append("\n\n".join(current))

    # A trailing chunk shorter than min_words carries little signal on its own;
    # merge it back into its neighbour instead of dropping text.
    if len(chunks) > 1 and _word_count(chunks[-1]) < config.min_words:
        chunks[-2] = f"{chunks[-2]}\n\n{chunks[-1]}"
        chunks.pop()
    return chunks


def _split_long_block(block: str, config: ChunkingConfig) -> list[str]:
    """Split one oversized paragraph into overlapping word windows."""
    words = block.split()
    step = config.max_words - config.overlap_words
    return [
        " ".join(words[start : start + config.max_words])
        for start in range(0, len(words), step)
        if words[start : start + config.max_words]
    ]


def _fixed_chunks(text: str, max_words: int, overlap_words: int) -> list[str]:
    words = text.split()
    step = max_words - overlap_words
    return [" ".join(words[start : start + max_words]) for start in range(0, len(words), step)]


def _normalize(block: str) -> str:
    return "\n".join(line.rstrip() for line in block.splitlines()).strip()


def _word_count(text: str) -> int:
    return len(text.split())
