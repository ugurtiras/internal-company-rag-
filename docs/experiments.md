# Experiments Log

| Date | ID | Change | Config | Metrics | Decision |
|---|---|---|---|---|---|
| 2026-12-17 | EXP-001 | LLM benchmark on identical retrieved context | e5-base, heading-180, top_k 5, 11 questions | `llama3.1:8b`: 8/8 key facts, 8/8 citations, 2/2 "no answer", 0 leaks, ~45 s/answer on CPU | Keep `llama3.1:8b` as default generator |
| 2026-12-18 | EXP-002 | Ground truth set v1 | 178 questions, all 96 docs covered | 134 literal + 22 paraphrased factual, 6 multi-doc, 8 unanswerable, 8 access-denied | Use for all retrieval experiments |
| 2026-12-18 | EXP-003 | Embedding model comparison | 5 embedders × 6 chunkings, dense search | Best MRR@10: bge-m3 0.952, e5-base 0.936, e5-small 0.923, MiniLM 0.761, hashing 0.583 | e5-base stays default; bge-m3 is the quality candidate (see below) |
| 2026-12-18 | EXP-004 | Chunking strategy comparison | heading vs fixed, 100/180/300 words | e5-base: heading 0.936 vs fixed 0.898–0.930 | Keep heading-180 |
| 2026-12-18 | EXP-005 | Retrieval method comparison | BM25 (F5 stemming), dense, hybrid (RRF) | Paraphrase MRR: BM25 0.561, e5-base 0.852, bge-m3 0.932, hybrid e5-base 0.775 | Keep dense-only; hybrid not adopted |
| 2026-12-18 | EXP-006 | Access control under evaluation | 60 runs × 178 questions in own scope | 0 leaked chunks, 0 forbidden docs retrieved | Filter + re-check confirmed |

Full tables: `eval/results/retrieval/report.md` (re-generate with
`python eval/retrieval_experiments.py`). Raw data: `summary.json`, `per_question.jsonl`.

## Setup

- **Corpus:** 96 synthetic Turkish documents, 9 access labels.
- **Questions:** `eval/ground_truth.jsonl`, 178 items. Every question is asked with the
  asker's own department and grants, through the production `retrieve()` function, so the
  access filter is always active.
- **Metrics (document level, 162 answerable questions):** Hit@k (a relevant document is in
  the top k), MRR@10, Recall@5 for multi-document questions. Chunks of the same document
  are collapsed before scoring.
- **Grid:** chunking {heading, fixed} × {100, 180, 300} words; embedders hashing-512,
  `paraphrase-multilingual-MiniLM-L12-v2`, `multilingual-e5-small`, `multilingual-e5-base`,
  `bge-m3`; methods dense, BM25, hybrid (reciprocal rank fusion, k = 60). 60 runs.
- **Hardware:** CPU only (8 logical cores, 16 GB RAM), no GPU.

## EXP-003 Embedding models (heading-180 chunking)

| Embedder | Params | Hit@1 | Hit@5 | MRR@10 | Paraphrase MRR | Index (s) | Query (ms) |
|---|---|---|---|---|---|---|---|
| hashing (baseline) | — | 45.1 | 72.8 | 0.559 | 0.136 | 0.1 | 1 |
| MiniLM-L12 | 118M | 65.4 | 92.0 | 0.759 | 0.609 | 24 | 100 |
| e5-small | 118M | 86.4 | 100.0 | 0.920 | 0.759 | 25 | 55 |
| **e5-base (default)** | 278M | 89.5 | 99.4 | 0.936 | 0.852 | 93 | 104 |
| bge-m3 | 568M | 91.4 | 98.8 | 0.948 | 0.932 | 332 | 281 |

Findings:

- Neural models beat the hashing baseline by a wide margin; on paraphrased questions
  hashing is almost random (0.14), because it only matches surface tokens.
- **MiniLM underperforms because of truncation:** its maximum input is 128 tokens, so 91%
  of fixed-180 chunks (9% of heading chunks) are silently cut. The E5 models and bge-m3
  truncate 0%. Model input length must match chunk size.
- **bge-m3 is the best model**, mostly on paraphrased questions (+8 points MRR over
  e5-base), but indexing is 3.5× and query embedding 2.7× slower on CPU, and the model is
  2.2 GB. e5-base is kept as the default for the CPU demo; bge-m3 is the candidate if
  answer quality on colloquial questions matters more than latency (to be confirmed with
  end-to-end answer evaluation).
- e5-small reaches 98% of e5-base MRR at half the latency: a good option for weak hardware.

## EXP-004 Chunking

| Chunking | Chunks | Avg words | e5-base MRR | bge-m3 MRR | BM25 MRR |
|---|---|---|---|---|---|
| heading-100 | 593 | 37 | 0.936 | 0.952 | 0.876 |
| heading-180 | 590 | 37 | 0.936 | 0.948 | 0.877 |
| heading-300 | 590 | 37 | 0.936 | 0.948 | 0.877 |
| fixed-100 | 341 | 81 | 0.904 | 0.945 | 0.899 |
| fixed-180 | 193 | 134 | 0.930 | 0.913 | 0.897 |
| fixed-300 | 137 | 174 | 0.898 | 0.889 | 0.896 |

Findings:

- **Heading-aware chunking is better for dense retrieval** (e5-base +0.6 to +3.8 points,
  bge-m3 +0.3 to +6.3 points MRR): one chunk = one section = one topic.
- **`max_words` barely matters for heading chunking on this corpus**: sections average
  37 words, so only 3 of 590 sections exceed 100 words and none exceeds 180. The size limit is a safety net for
  long sections, not a tuning knob here.
- Larger fixed windows hurt dense models (topics get mixed in one vector) but slightly help
  BM25 (more term evidence per chunk).

## EXP-005 Retrieval method

| Method (heading-180) | All MRR | Literal MRR | Paraphrase MRR |
|---|---|---|---|
| BM25 + F5 stemming | 0.877 | 0.926 | 0.561 |
| dense e5-base | 0.936 | 0.949 | 0.852 |
| hybrid e5-base (RRF) | 0.927 | 0.951 | 0.775 |
| dense bge-m3 | 0.948 | 0.951 | 0.932 |
| hybrid bge-m3 (RRF) | 0.937 | 0.953 | 0.837 |

Findings:

- On literal questions all methods are within 2.7 points (0.926–0.953). BM25 is a strong
  baseline for questions that reuse document wording, but drops sharply
  on colloquial paraphrases ("Düğünüm var, kaç gün izin alabilirim?" vs. "Evlilik: 3 iş
  günü"). Questions written from the documents overestimate lexical methods; the
  paraphrase subset was added for this reason.
- Hybrid (RRF) helps weak dense models (MiniLM +0.15 MRR) but **hurts strong ones on
  paraphrases**: when BM25 is wrong it pulls irrelevant chunks up. Plain RRF is therefore
  not adopted; a weighted fusion or a cross-encoder re-ranker is a candidate for the
  second semester.

## EXP-006 Access control and "no answer" detection

- 60 runs × 178 questions: **0** chunks outside the asker's scope, **0** forbidden
  documents retrieved, including the 8 access-denied questions (e.g. `ik` without the
  `ik_gizli` grant asking for salary bands).
- Mean top-1 similarity for answerable vs. unanswerable questions differs by only
  0.03–0.13. **A score threshold cannot reliably reject unanswerable questions**; the "no
  answer" decision is left to the LLM via the system prompt (2/2 correct in EXP-001), to be
  measured on the full set with RAGAS-style metrics in the second semester.

## Error analysis (best run, heading-100 + bge-m3)

Only 2 of 162 answerable questions miss the relevant document in the top 5:

- `dst-004-escalation`: "1 saat içinde çözüm yolu çıkmazsa kime yükselir?" retrieves the
  priority matrix (DST-001) first; the answer sits in DST-004 at rank 7. Several support
  documents share the same P1 vocabulary.
- `huk-002-termination`: "fesih için kaç gün önceden bildirim" — the fact (60 days) is one
  sentence inside a long "standard template" section of HUK-002; the section vector is
  dominated by other contract terms.

Both are cases where the answer is a minor detail in a section about something else;
smaller sub-section chunks or a re-ranker would address them.

## Limitations

- Questions were written by the author from the documents (except the paraphrase subset),
  which favours lexical overlap; the paraphrase subset quantifies this bias.
- Synthetic corpus of 96 short documents; absolute scores are high and differences between
  the top configurations are 1–2 points (a few questions). Rankings, not the decimals, are
  the result.
- Retrieval only. End-to-end answer quality (faithfulness, correctness) on all 178
  questions is the next step; on CPU, `llama3.1:8b` needs ~45 s per answer (~2.5 h per run).
