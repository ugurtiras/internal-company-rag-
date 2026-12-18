"""Ground truth question set (eval/ground_truth.jsonl) loading and validation."""

import json
from dataclasses import dataclass
from pathlib import Path

from src.ingestion.access import AccessScope, allowed_labels

QUESTION_TYPES = frozenset({"factual", "multi_doc", "unanswerable", "access_denied"})


@dataclass(frozen=True)
class GroundTruthItem:
    id: str
    type: str
    question: str
    department: str
    extra_labels: frozenset[str]
    answerable: bool
    relevant_docs: tuple[str, ...]
    forbidden_docs: tuple[str, ...]
    expected_keywords: tuple[str, ...]
    reference: str
    tags: frozenset[str] = frozenset()

    def scope(self, user_id: str = "eval") -> AccessScope:
        return AccessScope(user_id, self.department, self.extra_labels)


def load_ground_truth(path: Path | str) -> list[GroundTruthItem]:
    """Parse a JSONL ground truth file; raise ValueError on malformed items."""
    items: list[GroundTruthItem] = []
    seen: set[str] = set()
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        raw = json.loads(line)
        item = GroundTruthItem(
            id=raw["id"],
            type=raw["type"],
            question=raw["question"],
            department=raw["department"],
            extra_labels=frozenset(raw.get("extra_labels", [])),
            answerable=bool(raw["answerable"]),
            relevant_docs=tuple(raw.get("relevant_docs", [])),
            forbidden_docs=tuple(raw.get("forbidden_docs", [])),
            expected_keywords=tuple(raw.get("expected_keywords", [])),
            reference=raw.get("reference", ""),
            tags=frozenset(raw.get("tags", [])),
        )
        _check(item, number, seen)
        seen.add(item.id)
        items.append(item)
    return items


def validate_against_corpus(items: list[GroundTruthItem], doc_labels: dict[str, str]) -> list[str]:
    """Return problems: unknown doc ids, relevant docs the asker cannot see, or
    forbidden docs the asker *can* see (which would make the item meaningless)."""
    problems: list[str] = []
    for item in items:
        allowed = allowed_labels(item.scope())
        for doc_id in item.relevant_docs + item.forbidden_docs:
            if doc_id not in doc_labels:
                problems.append(f"{item.id}: unknown document {doc_id}")
        for doc_id in item.relevant_docs:
            if doc_id in doc_labels and doc_labels[doc_id] not in allowed:
                problems.append(f"{item.id}: relevant {doc_id} is not visible to the asker")
        for doc_id in item.forbidden_docs:
            if doc_id in doc_labels and doc_labels[doc_id] in allowed:
                problems.append(f"{item.id}: forbidden {doc_id} is visible to the asker")
    return problems


def _check(item: GroundTruthItem, line: int, seen: set[str]) -> None:
    where = f"line {line} ({item.id})"
    if item.id in seen:
        raise ValueError(f"{where}: duplicate id")
    if item.type not in QUESTION_TYPES:
        raise ValueError(f"{where}: unknown type {item.type!r}")
    if item.answerable != (item.type in {"factual", "multi_doc"}):
        raise ValueError(f"{where}: answerable does not match type")
    if item.answerable and not item.relevant_docs:
        raise ValueError(f"{where}: answerable item needs relevant_docs")
    if not item.answerable and item.relevant_docs:
        raise ValueError(f"{where}: unanswerable item must not list relevant_docs")
