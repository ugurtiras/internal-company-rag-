import json
from pathlib import Path

import pytest

from src.evaluation.ground_truth import load_ground_truth, validate_against_corpus
from src.evaluation.metrics import (
    dedupe_docs,
    first_relevant_rank,
    hit_at_k,
    recall_at_k,
    reciprocal_rank,
)
from src.ingestion.loader import load_directory

ROOT = Path(__file__).resolve().parents[1]


def test_dedupe_keeps_first_occurrence_order():
    assert dedupe_docs(["A", "B", "A", "C", "B"]) == ["A", "B", "C"]


def test_rank_is_document_level():
    # Two chunks of A must not push B down to rank 3.
    ranked = ["A", "A", "B"]
    assert first_relevant_rank(ranked, {"B"}) == 2
    assert hit_at_k(ranked, {"B"}, 2) == 1.0
    assert reciprocal_rank(ranked, {"B"}) == 0.5


def test_missing_relevant_document_scores_zero():
    assert first_relevant_rank(["A", "B"], {"Z"}) is None
    assert hit_at_k(["A", "B"], {"Z"}, 5) == 0.0
    assert reciprocal_rank(["A", "B"], {"Z"}) == 0.0


def test_reciprocal_rank_respects_cutoff():
    assert reciprocal_rank(["A", "B", "C"], {"C"}, k=2) == 0.0
    assert reciprocal_rank(["A", "B", "C"], {"C"}, k=3) == pytest.approx(1 / 3)


def test_recall_counts_each_relevant_document_once():
    assert recall_at_k(["A", "A", "B", "C"], {"A", "C", "D"}, 3) == pytest.approx(2 / 3)
    with pytest.raises(ValueError):
        recall_at_k(["A"], set(), 5)


def _write(tmp_path, *items):
    path = tmp_path / "gt.jsonl"
    path.write_text("\n".join(json.dumps(i) for i in items), encoding="utf-8")
    return path


def _item(**overrides):
    item = {
        "id": "q1",
        "type": "factual",
        "department": "ik",
        "question": "Soru?",
        "answerable": True,
        "relevant_docs": ["IK-003"],
    }
    item.update(overrides)
    return item


def test_loader_rejects_duplicates_and_inconsistent_items(tmp_path):
    with pytest.raises(ValueError, match="duplicate"):
        load_ground_truth(_write(tmp_path, _item(), _item()))
    with pytest.raises(ValueError, match="relevant_docs"):
        load_ground_truth(_write(tmp_path, _item(relevant_docs=[])))
    with pytest.raises(ValueError, match="answerable"):
        load_ground_truth(_write(tmp_path, _item(type="unanswerable")))


def test_validation_flags_invisible_relevant_and_visible_forbidden(tmp_path):
    items = load_ground_truth(
        _write(
            tmp_path,
            _item(id="hidden", relevant_docs=["IK-006"]),
            _item(
                id="leaky",
                type="access_denied",
                answerable=False,
                relevant_docs=[],
                forbidden_docs=["IK-003"],
            ),
        )
    )
    labels = {"IK-003": "tum_calisanlar", "IK-006": "ik_gizli"}
    problems = validate_against_corpus(items, labels)
    assert any("hidden" in p and "not visible" in p for p in problems)
    assert any("leaky" in p and "is visible" in p for p in problems)


def test_repository_ground_truth_is_consistent_with_corpus():
    items = load_ground_truth(ROOT / "eval" / "ground_truth.jsonl")
    documents = load_directory(ROOT / "data" / "raw").documents
    labels = {d.doc_id: d.access_label for d in documents}
    assert validate_against_corpus(items, labels) == []
    covered = {doc for item in items for doc in item.relevant_docs}
    assert covered == set(labels), "every document should be covered by a question"
