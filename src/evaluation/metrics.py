"""Document-level retrieval metrics.

Retrieval returns chunks, but the ground truth names documents. A ranked list of
chunks is therefore reduced to a ranked list of doc ids (first occurrence wins)
before scoring, so two chunks of the same document do not count twice.
"""

from collections.abc import Collection, Sequence


def dedupe_docs(ranked_doc_ids: Sequence[str]) -> list[str]:
    """Keep the first occurrence of every doc id, preserving rank order."""
    seen: set[str] = set()
    ordered: list[str] = []
    for doc_id in ranked_doc_ids:
        if doc_id not in seen:
            seen.add(doc_id)
            ordered.append(doc_id)
    return ordered


def first_relevant_rank(ranked_doc_ids: Sequence[str], relevant: Collection[str]) -> int | None:
    """1-based rank of the first relevant document, or None if none was retrieved."""
    for rank, doc_id in enumerate(dedupe_docs(ranked_doc_ids), start=1):
        if doc_id in relevant:
            return rank
    return None


def hit_at_k(ranked_doc_ids: Sequence[str], relevant: Collection[str], k: int) -> float:
    """1.0 if any relevant document is among the top k distinct documents."""
    rank = first_relevant_rank(ranked_doc_ids, relevant)
    return 1.0 if rank is not None and rank <= k else 0.0


def reciprocal_rank(
    ranked_doc_ids: Sequence[str], relevant: Collection[str], k: int | None = None
) -> float:
    """1 / rank of the first relevant document (0 if missing or beyond k)."""
    rank = first_relevant_rank(ranked_doc_ids, relevant)
    if rank is None or (k is not None and rank > k):
        return 0.0
    return 1.0 / rank


def recall_at_k(ranked_doc_ids: Sequence[str], relevant: Collection[str], k: int) -> float:
    """Share of relevant documents found among the top k distinct documents."""
    if not relevant:
        raise ValueError("recall is undefined without relevant documents")
    top = set(dedupe_docs(ranked_doc_ids)[:k])
    return len(top & set(relevant)) / len(set(relevant))
