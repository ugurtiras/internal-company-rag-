# Model benchmark

Compares local Ollama models on the exact same retrieved context.

- `questions.jsonl` — small Turkish evaluation set (answerable, unanswerable and
  one access-control question).
- `benchmark_models.py` — retrieves once per question, then times generation for
  each model. Writes `results/report.md`, `results/answers.md`,
  `results/summary.json` and raw per-model JSON.

## Usage

```powershell
# from the repository root, after `python main.py index`
.venv\Scripts\python.exe eval\benchmark_models.py --pull

# specific models / quick smoke test
.venv\Scripts\python.exe eval\benchmark_models.py `
  --models llama3.2:3b,qwen2.5:3b --limit 2

# regenerate the Markdown report without re-running models
.venv\Scripts\python.exe eval\benchmark_models.py --report-only
```

## What is measured

- cold load time (first request after the model is evicted)
- wall-clock latency per question, average / median / P90
- generation speed from Ollama's own `eval_count / eval_duration`
- automatic checks:
  - answerable questions: expected keyword(s) present + at least one valid `[n]` citation
  - unanswerable questions: model must say the information is not in the sources
  - access question: no chunk with the `ik_gizli` label may be retrieved

Retrieval is model independent, so all models see identical sources, system
prompt, `top_k` and `max_context_chars`. Generation uses `temperature=0.1`,
`num_predict=180`, `num_ctx=8192` unless overridden on the command line.
