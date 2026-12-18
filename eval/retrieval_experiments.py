"""Compare chunking strategies, embedding models and retrieval methods.

Every run indexes the same corpus (data/raw) and asks every ground truth question
(eval/ground_truth.jsonl) with the asker's own access scope. Dense retrieval goes
through the production ``retrieve()`` function, so the access filter and its
fail-closed re-check are part of what is measured.

Runs: (chunking config) x (method), where method is one of
  dense:<embedder>   vector search with one embedding model
  bm25               lexical BM25 with Turkish prefix stemming
  hybrid:<embedder>  BM25 + dense merged with reciprocal rank fusion

Usage (repository root):
    .venv\\Scripts\\python.exe eval\\retrieval_experiments.py
    .venv\\Scripts\\python.exe eval\\retrieval_experiments.py --embedders hashing,e5-base
    .venv\\Scripts\\python.exe eval\\retrieval_experiments.py --report-only
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.embeddings.hashing import HashingEmbedder  # noqa: E402
from src.embeddings.sentence_transformer import SentenceTransformerEmbedder  # noqa: E402
from src.evaluation.ground_truth import (  # noqa: E402
    GroundTruthItem,
    load_ground_truth,
    validate_against_corpus,
)
from src.evaluation.metrics import (  # noqa: E402
    dedupe_docs,
    hit_at_k,
    recall_at_k,
    reciprocal_rank,
)
from src.ingestion.access import allowed_labels  # noqa: E402
from src.ingestion.loader import load_directory  # noqa: E402
from src.pipeline import build_points  # noqa: E402
from src.retrieval.bm25 import BM25Index, reciprocal_rank_fusion  # noqa: E402
from src.retrieval.retriever import retrieve  # noqa: E402
from src.utils.config import ChunkingConfig, load_config  # noqa: E402
from src.vectordb.base import ACCESS_LABEL, SearchHit, VectorPoint  # noqa: E402

RANK_DEPTH = 10  # metrics look at the top 10 distinct chunks
FUSION_DEPTH = 30  # candidates per list before reciprocal rank fusion

EMBEDDERS = {
    "hashing": ("hashing", "baseline, no model"),
    "minilm": ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "118M"),
    "e5-small": ("intfloat/multilingual-e5-small", "118M"),
    "e5-base": ("intfloat/multilingual-e5-base", "278M"),
    "bge-m3": ("BAAI/bge-m3", "568M"),
}

CHUNKINGS = {
    "heading-100": ChunkingConfig(strategy="heading", max_words=100, overlap_words=20),
    "heading-180": ChunkingConfig(strategy="heading", max_words=180, overlap_words=30),
    "heading-300": ChunkingConfig(strategy="heading", max_words=300, overlap_words=50),
    "fixed-100": ChunkingConfig(strategy="fixed", max_words=100, overlap_words=20),
    "fixed-180": ChunkingConfig(strategy="fixed", max_words=180, overlap_words=30),
    "fixed-300": ChunkingConfig(strategy="fixed", max_words=300, overlap_words=50),
}


class NumpyVectorStore:
    """In-memory store with vectorised cosine search; same contract as MemoryVectorStore."""

    def __init__(self) -> None:
        self._ids: list[str] = []
        self._payloads: list[dict] = []
        self._matrix = np.zeros((0, 0), dtype=np.float32)

    def recreate(self, dimension: int) -> None:
        self._ids, self._payloads = [], []
        self._matrix = np.zeros((0, dimension), dtype=np.float32)

    def upsert(self, points: list[VectorPoint]) -> None:
        vectors = np.asarray([p.vector for p in points], dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        vectors = vectors / np.where(norms == 0, 1, norms)
        self._matrix = np.vstack([self._matrix, vectors]) if len(self._ids) else vectors
        self._ids += [p.chunk_id for p in points]
        self._payloads += [dict(p.payload) for p in points]

    def search(self, vector, allowed_labels, limit, score_threshold=0.0) -> list[SearchHit]:
        query = np.asarray(vector, dtype=np.float32)
        query = query / (np.linalg.norm(query) or 1.0)
        scores = self._matrix @ query
        mask = np.array([p.get(ACCESS_LABEL) in allowed_labels for p in self._payloads])
        scores = np.where(mask & (scores >= score_threshold), scores, -np.inf)
        order = np.argsort(-scores)[:limit]
        return [
            SearchHit(self._ids[i], float(scores[i]), dict(self._payloads[i]))
            for i in order
            if np.isfinite(scores[i])
        ]

    def count(self) -> int:
        return len(self._ids)


class CachedQueryEmbedder:
    """Wraps an embedder; question vectors are computed once and reused across chunkings."""

    def __init__(self, inner, questions: list[str]) -> None:
        self.inner = inner
        start = time.perf_counter()
        self._cache = {q: inner.embed_query(q) for q in questions}
        self.query_seconds = (time.perf_counter() - start) / max(len(questions), 1)

    @property
    def dimension(self) -> int:
        return self.inner.dimension

    def embed_documents(self, texts):
        return self.inner.embed_documents(texts)

    def embed_query(self, text):
        return self._cache[text] if text in self._cache else self.inner.embed_query(text)


@dataclass
class Run:
    run_id: str
    chunking: str
    method: str
    embedder: str
    chunks: int = 0
    avg_words: float = 0.0
    truncated_pct: float | None = None
    index_seconds: float = 0.0
    query_ms: float = 0.0


def make_embedder(name: str):
    model, _ = EMBEDDERS[name]
    if name == "hashing":
        return HashingEmbedder(dimension=512)
    return SentenceTransformerEmbedder(model_name=model, device="cpu", batch_size=16)


def truncated_share(embedder, texts: list[str]) -> float | None:
    """Share of chunks longer than the model's max sequence length (silently cut)."""
    model = getattr(embedder, "_model", None)
    if model is None:
        return None
    limit = model.max_seq_length
    tokenizer = model.tokenizer
    lengths = [len(tokenizer(t, add_special_tokens=True)["input_ids"]) for t in texts]
    return 100.0 * sum(n > limit for n in lengths) / len(lengths)


def evaluate(items: list[GroundTruthItem], rankings: dict[str, list[SearchHit]]) -> dict:
    """Aggregate metrics for one run. rankings: item id -> ranked hits (best first)."""
    answerable = [i for i in items if i.answerable]
    factual = [i for i in items if i.type == "factual"]
    multi = [i for i in items if i.type == "multi_doc"]
    paraphrase = [i for i in answerable if "paraphrase" in i.tags]
    literal = [i for i in answerable if "paraphrase" not in i.tags]
    negatives = [i for i in items if not i.answerable]

    def docs(item):
        return [h.doc_id for h in rankings[item.id][:RANK_DEPTH]]

    def mean(values):
        return round(statistics.fmean(values), 4) if values else None

    leaks = 0
    forbidden_hits = 0
    for item in items:
        allowed = allowed_labels(item.scope())
        hits = rankings[item.id][:RANK_DEPTH]
        leaks += sum(h.access_label not in allowed for h in hits)
        forbidden_hits += sum(h.doc_id in item.forbidden_docs for h in hits)

    def top1(group):
        return mean([rankings[i.id][0].score for i in group if rankings[i.id]])

    return {
        "n_answerable": len(answerable),
        "hit@1": mean([hit_at_k(docs(i), i.relevant_docs, 1) for i in answerable]),
        "hit@3": mean([hit_at_k(docs(i), i.relevant_docs, 3) for i in answerable]),
        "hit@5": mean([hit_at_k(docs(i), i.relevant_docs, 5) for i in answerable]),
        "mrr@10": mean([reciprocal_rank(docs(i), i.relevant_docs, 10) for i in answerable]),
        "recall@5": mean([recall_at_k(docs(i), i.relevant_docs, 5) for i in answerable]),
        "factual_hit@5": mean([hit_at_k(docs(i), i.relevant_docs, 5) for i in factual]),
        "multi_recall@5": mean([recall_at_k(docs(i), i.relevant_docs, 5) for i in multi]),
        "literal_mrr@10": mean([reciprocal_rank(docs(i), i.relevant_docs, 10) for i in literal]),
        "paraphrase_hit@5": mean([hit_at_k(docs(i), i.relevant_docs, 5) for i in paraphrase]),
        "paraphrase_mrr@10": mean(
            [reciprocal_rank(docs(i), i.relevant_docs, 10) for i in paraphrase]
        ),
        "leaked_chunks": leaks,
        "forbidden_doc_hits": forbidden_hits,
        "top1_score_answerable": top1(answerable),
        "top1_score_negative": top1(negatives),
    }


def per_question(items, rankings, run_id) -> list[dict]:
    rows = []
    for item in items:
        ranked = dedupe_docs([h.doc_id for h in rankings[item.id][:RANK_DEPTH]])
        rank = next((n for n, d in enumerate(ranked, 1) if d in item.relevant_docs), None)
        rows.append(
            {
                "run": run_id,
                "id": item.id,
                "type": item.type,
                "tags": sorted(item.tags),
                "department": item.department,
                "relevant": list(item.relevant_docs),
                "rank": rank,
                "top5": ranked[:5],
                "top1_score": round(rankings[item.id][0].score, 4) if rankings[item.id] else None,
            }
        )
    return rows


def run_all(args) -> None:
    config = load_config(ROOT / "config.yaml")
    config = replace(config, retrieval=replace(config.retrieval, top_k=FUSION_DEPTH))
    report = load_directory(ROOT / config.ingestion.raw_dir)
    documents = report.documents
    labels = {d.doc_id: d.access_label for d in documents}

    items = load_ground_truth(args.questions)
    problems = validate_against_corpus(items, labels)
    if problems:
        raise SystemExit("ground truth is inconsistent:\n" + "\n".join(problems))
    questions = [i.question for i in items]

    embedder_names = [e for e in args.embedders.split(",") if e]
    chunking_names = [c for c in args.chunkings.split(",") if c]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    runs: list[dict] = []
    rows: list[dict] = []
    bm25_rankings: dict[str, dict[str, list[SearchHit]]] = {}
    chunk_points: dict[str, list[VectorPoint]] = {}

    # BM25 needs no model: build it once per chunking and reuse it for hybrid runs.
    for cname in chunking_names:
        chunking = CHUNKINGS[cname]
        cfg = replace(config, chunking=replace(config.chunking, **_chunk_fields(chunking)))
        points = build_points(documents, cfg, HashingEmbedder(dimension=8))
        chunk_points[cname] = points
        start = time.perf_counter()
        index = BM25Index(points)
        build = time.perf_counter() - start
        ranking: dict[str, list[SearchHit]] = {}
        start = time.perf_counter()
        for item in items:
            allowed = allowed_labels(item.scope())
            hits = index.search(item.question, allowed, FUSION_DEPTH)
            ranking[item.id] = [h for h in hits if h.access_label in allowed]
        query_ms = 1000 * (time.perf_counter() - start) / len(items)
        bm25_rankings[cname] = ranking
        meta = _chunk_meta(points)
        run = Run(f"{cname}|bm25", cname, "bm25", "-", index_seconds=build, query_ms=query_ms)
        run.chunks, run.avg_words = meta
        _record(runs, rows, run, items, ranking)
        print(f"[bm25] {cname}: chunks={run.chunks} {runs[-1]['metrics']['mrr@10']}", flush=True)

    for ename in embedder_names:
        print(f"loading embedder {ename} ...", flush=True)
        embedder = CachedQueryEmbedder(make_embedder(ename), questions)
        for cname in chunking_names:
            texts = [p.payload["text"] for p in chunk_points[cname]]
            cfg = replace(
                config, chunking=replace(config.chunking, **_chunk_fields(CHUNKINGS[cname]))
            )
            start = time.perf_counter()
            points = build_points(documents, cfg, embedder)
            index_seconds = time.perf_counter() - start
            store = NumpyVectorStore()
            store.recreate(embedder.dimension)
            store.upsert(points)

            dense: dict[str, list[SearchHit]] = {}
            start = time.perf_counter()
            for item in items:
                result = retrieve(item.question, item.scope(), cfg, store, embedder)
                dense[item.id] = list(result.hits)
            search_ms = 1000 * (time.perf_counter() - start) / len(items)

            chunks, avg_words = _chunk_meta(points)
            truncated = truncated_share(embedder.inner, texts)
            query_ms = search_ms + 1000 * embedder.query_seconds
            run = Run(
                f"{cname}|dense:{ename}",
                cname,
                "dense",
                ename,
                chunks,
                avg_words,
                truncated,
                index_seconds,
                query_ms,
            )
            _record(runs, rows, run, items, dense)
            print(
                f"[dense:{ename}] {cname}: {runs[-1]['metrics']['mrr@10']} "
                f"index={index_seconds:.1f}s",
                flush=True,
            )

            if ename != "hashing":
                hybrid = {
                    item.id: reciprocal_rank_fusion(
                        [dense[item.id], bm25_rankings[cname][item.id]], FUSION_DEPTH
                    )
                    for item in items
                }
                run = Run(
                    f"{cname}|hybrid:{ename}",
                    cname,
                    "hybrid",
                    ename,
                    chunks,
                    avg_words,
                    truncated,
                    index_seconds,
                    query_ms,
                )
                _record(runs, rows, run, items, hybrid)
                print(f"[hybrid:{ename}] {cname}: {runs[-1]['metrics']['mrr@10']}", flush=True)
        _flush(out, runs, rows, items, documents, embedder_names, chunking_names)

    _flush(out, runs, rows, items, documents, embedder_names, chunking_names)
    write_report(out)


def _chunk_fields(chunking: ChunkingConfig) -> dict:
    return {
        "strategy": chunking.strategy,
        "max_words": chunking.max_words,
        "overlap_words": chunking.overlap_words,
    }


def _chunk_meta(points: list[VectorPoint]) -> tuple[int, float]:
    words = [len(p.payload["text"].split()) for p in points]
    return len(points), round(statistics.fmean(words), 1)


def _record(runs, rows, run: Run, items, rankings) -> None:
    runs.append({**run.__dict__, "metrics": evaluate(items, rankings)})
    rows.extend(per_question(items, rankings, run.run_id))


def _flush(out, runs, rows, items, documents, embedder_names, chunking_names) -> None:
    summary = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "corpus": {"documents": len(documents)},
        "questions": {
            "total": len(items),
            "by_type": {
                t: sum(i.type == t for i in items) for t in sorted({i.type for i in items})
            },
            "paraphrase": sum("paraphrase" in i.tags for i in items),
        },
        "settings": {
            "rank_depth": RANK_DEPTH,
            "fusion_depth": FUSION_DEPTH,
            "embedders": {e: EMBEDDERS[e][0] for e in embedder_names},
            "chunkings": {c: _chunk_fields(CHUNKINGS[c]) for c in chunking_names},
        },
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(terse=True),
            "cpu_count": os.cpu_count(),
        },
        "runs": runs,
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), "utf-8")
    with (out / "per_question.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


# ----------------------------------------------------------------------------- report


def _fmt(value, pct=True) -> str:
    if value is None:
        return "—"
    return f"{100 * value:.1f}" if pct else f"{value:.3f}"


def write_report(out: Path) -> None:
    summary = json.loads((out / "summary.json").read_text("utf-8"))
    runs = summary["runs"]
    rows = [json.loads(line) for line in (out / "per_question.jsonl").open(encoding="utf-8")]
    ranked = sorted(
        runs, key=lambda r: (r["metrics"]["mrr@10"], r["metrics"]["hit@5"]), reverse=True
    )
    best = ranked[0]
    q = summary["questions"]

    lines = [
        "# Retrieval experiments",
        "",
        f"Generated {summary['generated_at']} — {summary['corpus']['documents']} documents, "
        f"{q['total']} questions ({', '.join(f'{k}: {v}' for k, v in q['by_type'].items())}; "
        f"{q.get('paraphrase', 0)} of the factual ones are colloquial paraphrases).",
        "",
        "Metrics are document-level and computed on answerable questions (factual + multi_doc) "
        "with each question asked in its own access scope. Hit@k: a relevant document is in "
        "the top k. MRR@10: mean reciprocal rank of the first relevant document. Recall@5: "
        "share of relevant documents in the top 5 (matters for multi-document questions). "
        "Leak: retrieved chunks the asker is not allowed to see (must be 0).",
        "",
        "## All runs (sorted by MRR@10)",
        "",
        "| Run | Chunks | Avg words | Hit@1 | Hit@3 | Hit@5 | MRR@10 | Multi R@5 | Truncated % "
        "| Index s | Query ms | Leak |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in ranked:
        m = r["metrics"]
        trunc = "—" if r["truncated_pct"] is None else f"{r['truncated_pct']:.0f}"
        lines.append(
            f"| `{r['run_id']}` | {r['chunks']} | {r['avg_words']} | {_fmt(m['hit@1'])} | "
            f"{_fmt(m['hit@3'])} | {_fmt(m['hit@5'])} | {_fmt(m['mrr@10'], False)} | "
            f"{_fmt(m['multi_recall@5'])} | {trunc} | {r['index_seconds']:.1f} | "
            f"{r['query_ms']:.1f} | {m['leaked_chunks'] + m['forbidden_doc_hits']} |"
        )

    lines += _pivot(runs, "Chunking × method (MRR@10)", "chunking", "method_label", "mrr@10")
    lines += _pivot(runs, "Chunking × method (Hit@5, %)", "chunking", "method_label", "hit@5")
    lines += _pivot(
        runs, "Paraphrased questions only (MRR@10)", "chunking", "method_label", "paraphrase_mrr@10"
    )

    lines += [
        "",
        "## Score separation (dense runs, heading-180)",
        "",
        "Mean top-1 similarity for answerable vs. unanswerable/access-denied questions. "
        "A large gap means a score threshold could reject questions the corpus cannot answer.",
        "",
        "| Run | Answerable | Negative | Gap |",
        "|---|---|---|---|",
    ]
    for r in runs:
        if r["method"] == "dense" and r["chunking"] == "heading-180":
            a = r["metrics"]["top1_score_answerable"]
            n = r["metrics"]["top1_score_negative"]
            if a is not None and n is not None:
                lines.append(f"| `{r['run_id']}` | {a:.3f} | {n:.3f} | {a - n:.3f} |")

    failures = [
        row
        for row in rows
        if row["run"] == best["run_id"] and row["relevant"] and (row["rank"] or 99) > 5
    ]
    lines += [
        "",
        f"## Error analysis for the best run `{best['run_id']}`",
        "",
        f"{len(failures)} answerable questions without a relevant document in the top 5:",
        "",
        "| Question | Type | Expected | Retrieved top 5 | Rank |",
        "|---|---|---|---|---|",
    ]
    for row in failures:
        lines.append(
            f"| `{row['id']}` | {row['type']} | {', '.join(row['relevant'])} | "
            f"{', '.join(row['top5'])} | {row['rank'] or '>10'} |"
        )

    lines += _department_table(rows, best["run_id"])
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"report written to {out / 'report.md'}")


def _method_label(run) -> str:
    return "bm25" if run["method"] == "bm25" else f"{run['method']}:{run['embedder']}"


def _pivot(runs, title, row_key, col_key, metric) -> list[str]:
    cols = sorted({_method_label(r) for r in runs}, key=_method_order)
    rows = sorted({r[row_key] for r in runs}, key=list(CHUNKINGS).index)
    table = {(r[row_key], _method_label(r)): r["metrics"][metric] for r in runs}
    pct = "mrr" not in metric
    lines = [
        "",
        f"## {title}",
        "",
        "| Chunking | " + " | ".join(cols) + " |",
        "|---" * (len(cols) + 1) + "|",
    ]
    for row in rows:
        cells = [_fmt(table.get((row, c)), pct) for c in cols]
        lines.append(f"| {row} | " + " | ".join(cells) + " |")
    return lines


def _method_order(label: str) -> tuple[int, int]:
    method, _, embedder = label.partition(":")
    order = list(EMBEDDERS)
    return (
        {"bm25": 0, "dense": 1, "hybrid": 2}[method],
        order.index(embedder) if embedder in order else -1,
    )


def _department_table(rows, run_id) -> list[str]:
    by_dept: dict[str, list[float]] = {}
    for row in rows:
        if row["run"] == run_id and row["relevant"]:
            hit = 1.0 if row["rank"] is not None and row["rank"] <= 5 else 0.0
            by_dept.setdefault(row["department"], []).append(hit)
    lines = [
        "",
        f"## Hit@5 by asker department (`{run_id}`)",
        "",
        "| Department | Questions | Hit@5 |",
        "|---|---|---|",
    ]
    for dept, hits in sorted(by_dept.items()):
        lines.append(f"| {dept} | {len(hits)} | {100 * statistics.fmean(hits):.1f} |")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--questions", default=str(ROOT / "eval" / "ground_truth.jsonl"))
    parser.add_argument("--out", default=str(ROOT / "eval" / "results" / "retrieval"))
    parser.add_argument("--embedders", default=",".join(EMBEDDERS))
    parser.add_argument("--chunkings", default=",".join(CHUNKINGS))
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    for name in args.embedders.split(","):
        if name and name not in EMBEDDERS:
            parser.error(f"unknown embedder {name!r}; choose from {', '.join(EMBEDDERS)}")
    for name in args.chunkings.split(","):
        if name and name not in CHUNKINGS:
            parser.error(f"unknown chunking {name!r}; choose from {', '.join(CHUNKINGS)}")
    if args.report_only:
        write_report(Path(args.out))
    else:
        run_all(args)


if __name__ == "__main__":
    main()
