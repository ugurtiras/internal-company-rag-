# Changelog

## [Unreleased]
- Repo skeleton (M0)
- End-to-end pipeline (M1): heading-aware chunking, local embeddings with a hashing
  baseline, Qdrant/memory vector stores, access-filtered retrieval with fail-closed
  re-check, grounded Turkish prompt, Ollama client, `index`/`ask`/`stats` CLI.
- Config loader with validation and `RAG_*` environment overrides.
- Access scopes: public + own department + explicitly granted labels.
- Tests for chunking, config, embeddings, retrieval isolation and the full pipeline.
- FastAPI web layer (M2): `/ask`, `/health`, `/access-labels` and a single-page
  chat UI with department selection, extra grants, source cards and access badges.
- Ground truth set (`eval/ground_truth.jsonl`): 178 questions covering all 96 documents,
  including colloquial paraphrases, multi-document, unanswerable and access-denied cases,
  validated against the corpus by tests.
- Retrieval evaluation: document-level Hit@k / MRR / Recall@k metrics, BM25 baseline with
  Turkish prefix stemming, hybrid search with reciprocal rank fusion, and an experiment
  runner comparing chunking strategies, embedding models and retrieval methods.
- Architecture document (`docs/architecture.md`).
