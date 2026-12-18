# Internal Company RAG

Internal document assistant (RAG) with role-based access control.
Demo corpus: synthetic documents of the fictional company "Penguin Cloud".

Documents are retrieved and answered **only** within the asking user's access scope.
Access is enforced twice: as a vector-store metadata filter and again in Python,
so a broken backend cannot leak a restricted chunk.

## Quickstart

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
pytest
ruff check . && ruff format --check .
```

Ollama is used for generation. Any pulled model works; the config points at
`llama3.1:8b` by default. Then index and ask:

```bash
ollama pull llama3.1:8b
python main.py index
python main.py ask "Yıllık izin kaç iş günü?" --department ik
python main.py ask "Ücret bantları nedir?" --department ik --extra-label ik_gizli
```

No model or download available? The pipeline has dependency-free fallbacks:

```bash
# hashing embeddings + in-process store, no torch and no Qdrant needed
RAG_EMBEDDING_PROVIDER=hashing RAG_VECTORDB_PROVIDER=memory python main.py index
```

### Web UI

```bash
python -m src.api          # http://127.0.0.1:8000
python -m src.api --reload # development mode
```

The page asks for a user id, a department and optional extra grants, then shows
answers with numbered, expandable sources. Interactive API docs: `/docs`.

## How it works

```
data/raw/*.md
   │  ingestion: front matter + access label validation (invalid docs are rejected)
   ▼
chunking (heading-aware or fixed windows, config-driven)
   ▼
embeddings (local multilingual model, or hashing baseline)
   ▼
Qdrant collection named after model + chunk settings
   ▲
   │  retrieval: metadata filter on allowed labels + Python re-check (fail-closed)
   ▼
prompt with numbered sources → Ollama → answer with [n] citations
```

## Access model

| Scope | Sees |
|---|---|
| any employee | `tum_calisanlar` |
| department `ik`, `destek`, `finans`, ... | public + own department label |
| explicit grant (`--extra-label`) | whatever is granted, e.g. `ik_gizli` |

Nothing is inherited implicitly: `yonetim` does not see `ik_gizli` unless granted.
Unknown scopes raise an error instead of falling back to "see everything".

## Layout

| Path | Purpose |
|---|---|
| `src/ingestion/` | Load documents, validate access labels, resolve user scopes |
| `src/chunking/` | Split text into chunks (heading-aware, fixed) |
| `src/embeddings/` | Text to vectors (sentence-transformers, hashing baseline) |
| `src/vectordb/` | Vector store interface, Qdrant and in-memory backends |
| `src/retrieval/` | Similarity search with mandatory access filtering |
| `src/prompts/` | Prompt templates and source formatting |
| `src/llm/` | LLM client (Ollama) |
| `src/pipeline.py` | Indexing and answering end to end |
| `src/api/` | FastAPI app, chat UI and `/ask`, `/health` endpoints |
| `src/utils/` | Config loading and shared helpers |
| `tests/` | Unit and integration tests |
| `data/raw/` | Synthetic documents (versioned) |
| `src/evaluation/` | Ground truth loading/validation and retrieval metrics |
| `eval/` | Ground truth set (`ground_truth.jsonl`), retrieval and LLM experiments |
| `docs/` | Architecture, experiments log and ADRs |
| `config.yaml` | All tunable settings |

## Evaluation

`eval/ground_truth.jsonl` holds 178 questions (factual, multi-document, unanswerable and
access-denied), each with the asker's department and the relevant documents.

```bash
python eval/retrieval_experiments.py   # chunking x embedding x method grid
python eval/benchmark_models.py        # compare Ollama models on identical context
```

Results go to `eval/results/`; the findings are summarised in `docs/experiments.md`.
See `docs/architecture.md` for the system design.

## Configuration

All settings live in `config.yaml`; environment variables override them
(`RAG_LLM_MODEL`, `RAG_EMBEDDING_PROVIDER`, `RAG_VECTORDB_PROVIDER`, ...),
and a local `.env` is read automatically. See `.env.example`.

The Qdrant collection name includes the embedding model and chunk settings,
so changing either one creates a separate collection instead of mixing vectors.
