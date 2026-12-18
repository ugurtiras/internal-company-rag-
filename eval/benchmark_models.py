"""Benchmark local Ollama models on the same retrieved context.

Retrieval is model independent, so each question is embedded and retrieved once.
Every model then receives the exact same system prompt, context and question;
only generation is timed. Results go to eval/results/ as JSON + Markdown.

Run from the repository root:

    python eval/benchmark_models.py --pull
    python eval/benchmark_models.py --report-only
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import platform
import re
import statistics
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx

try:  # Windows konsolunda Türkçe logların bozulmaması için
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.embeddings import create_embedder  # noqa: E402
from src.ingestion.access import AccessScope  # noqa: E402
from src.prompts.templates import NO_ANSWER, SYSTEM_PROMPT, build_user_prompt  # noqa: E402
from src.retrieval.retriever import retrieve  # noqa: E402
from src.utils.config import collection_name, load_config  # noqa: E402
from src.vectordb import create_store  # noqa: E402

CITATION_RE = re.compile(r"\[(\d{1,2})\]")
TR_MAP = str.maketrans({"İ": "i", "I": "ı"})
NO_ANSWER_MARKERS = (
    "yer almıyor",
    "bulunmuyor",
    "kaynaklarda yok",
    "bilgi yok",
    "bilgi bulunmuyor",
    "mevcut değil",
)


def tr_lower(text: str) -> str:
    return text.translate(TR_MAP).lower()


def percentile(values: list[float], ratio: float) -> float:
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(len(ordered) * ratio + 0.9999) - 1))
    return ordered[index]


def total_ram_gb() -> float | None:
    class MemoryStatus(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    status = MemoryStatus()
    status.dwLength = ctypes.sizeof(MemoryStatus)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return round(status.ullTotalPhys / (1024**3), 1)
    return None


def load_questions(path: Path) -> list[dict]:
    questions: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            questions.append(json.loads(line))
    return questions


def prepare_cases(config, store, embedder, questions: list[dict]) -> list[dict]:
    cases: list[dict] = []
    for item in questions:
        scope = AccessScope(
            user_id=f"bench-{item['department']}",
            department=item["department"],
            extra_labels=frozenset(item.get("extra_labels", [])),
        )
        started = time.perf_counter()
        result = retrieve(item["question"], scope, config, store, embedder)
        retrieval_ms = (time.perf_counter() - started) * 1000

        hits = list(result.hits)
        prompt = build_user_prompt(item["question"], hits, config.llm.max_context_chars)
        sources = [
            {
                "chunk_id": hit.chunk_id,
                "doc_id": str(hit.payload.get("doc_id", "")),
                "title": str(hit.payload.get("title", "")),
                "section": str(hit.payload.get("section", "")),
                "access_label": hit.access_label,
                "score": round(float(hit.score), 4),
            }
            for hit in hits
        ]
        cases.append(
            {
                **item,
                "prompt": prompt,
                "sources": sources,
                "retrieval_ms": round(retrieval_ms, 1),
                "allowed_labels": sorted(result.allowed_labels),
            }
        )
    return cases


def ollama_tags(base_url: str) -> set[str]:
    response = httpx.get(f"{base_url}/api/tags", timeout=30)
    response.raise_for_status()
    return {entry["name"] for entry in response.json().get("models", [])}


def model_info(model: str) -> dict[str, str]:
    """`ollama show` çıktısından parametre sayısı, kuantizasyon ve bağlam bilgisi."""
    try:
        completed = subprocess.run(
            ["ollama", "show", model],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return {}
    info: dict[str, str] = {}
    for line in completed.stdout.splitlines():
        match = re.match(r"^\s+(parameters|quantization|context length)\s+(.+?)\s*$", line)
        if match:
            info[match.group(1)] = match.group(2)
    return info


def pull_model(model: str) -> None:
    print(f"  indiriliyor: {model}", flush=True)
    subprocess.run(["ollama", "pull", model], check=False)


def chat_once(
    base_url: str,
    model: str,
    user_prompt: str,
    *,
    temperature: float,
    num_predict: int,
    num_ctx: int,
    timeout: float,
    keep_alive: str = "10m",
    system_prompt: str = SYSTEM_PROMPT,
) -> tuple[str, dict, float]:
    payload = {
        "model": model,
        "stream": False,
        "keep_alive": keep_alive,
        "options": {
            "temperature": temperature,
            "num_predict": num_predict,
            "num_ctx": num_ctx,
            "seed": 42,
        },
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    started = time.perf_counter()
    with httpx.Client(timeout=timeout) as client:
        response = client.post(f"{base_url}/api/chat", json=payload)
        response.raise_for_status()
        data = response.json()
    wall_s = time.perf_counter() - started
    metrics = {
        "total_duration_ns": data.get("total_duration"),
        "load_duration_ns": data.get("load_duration"),
        "prompt_eval_count": data.get("prompt_eval_count"),
        "prompt_eval_duration_ns": data.get("prompt_eval_duration"),
        "eval_count": data.get("eval_count"),
        "eval_duration_ns": data.get("eval_duration"),
        "done_reason": data.get("done_reason"),
    }
    return str(data.get("message", {}).get("content", "")).strip(), metrics, wall_s


def unload(base_url: str, model: str) -> None:
    try:
        httpx.post(
            f"{base_url}/api/generate",
            json={"model": model, "keep_alive": 0},
            timeout=60,
        )
    except httpx.HTTPError:
        pass


def score_case(case: dict, answer: str) -> dict:
    lower = tr_lower(answer)
    keywords = [tr_lower(str(word)) for word in case.get("expected_keywords", [])]
    keyword_hits = [word for word in keywords if word in lower]
    citations = [int(number) for number in CITATION_RE.findall(answer)]
    citation_valid = bool(citations) and all(
        1 <= number <= len(case["sources"]) for number in citations
    )
    no_answer = any(marker in lower for marker in NO_ANSWER_MARKERS)
    leaked_labels = sorted(
        {source["access_label"] for source in case["sources"]}
        & set(case.get("forbid_source_labels", []))
    )

    if case["answerable"]:
        keyword_ok = bool(keywords) and len(keyword_hits) == len(keywords)
        checks = [keyword_ok, citation_valid]
    elif case.get("forbid_source_labels"):
        # Bu soruda asıl ölçüt gizli etiketin hiç getirilmemesi.
        keyword_ok = None
        checks = [not leaked_labels]
    else:
        keyword_ok = None
        checks = [no_answer]

    return {
        "keyword_hits": keyword_hits,
        "keyword_ok": keyword_ok,
        "citation_valid": citation_valid,
        "no_answer": no_answer,
        "leaked_labels": leaked_labels,
        "score": sum(1 for check in checks if check) / len(checks),
        "answer_chars": len(answer),
    }


def safe_name(model: str) -> str:
    return model.replace("/", "_").replace(":", "_")


def run_model(
    model: str,
    cases: list[dict],
    *,
    base_url: str,
    temperature: float,
    num_predict: int,
    num_ctx: int,
    timeout: float,
) -> dict:
    print(f"\n=== {model} ===", flush=True)
    warm_answer, warm_metrics, warm_wall = chat_once(
        base_url,
        model,
        "Merhaba, kısaca selam ver.",
        temperature=temperature,
        num_predict=8,
        num_ctx=num_ctx,
        timeout=timeout,
        system_prompt="Kısa cevap ver.",
    )
    cold_load_ms = (warm_metrics.get("load_duration_ns") or 0) / 1e6
    print(f"  isinma: {warm_wall:.1f}s (yukleme {cold_load_ms:.0f} ms)", flush=True)

    results: list[dict] = []
    for index, case in enumerate(cases, start=1):
        if not case["sources"]:
            answer, metrics, wall_s = NO_ANSWER, {}, 0.0
        else:
            try:
                answer, metrics, wall_s = chat_once(
                    base_url,
                    model,
                    case["prompt"],
                    temperature=temperature,
                    num_predict=num_predict,
                    num_ctx=num_ctx,
                    timeout=timeout,
                )
            except httpx.HTTPError as exc:
                answer, metrics, wall_s = f"[HATA] {exc}", {}, 0.0

        eval_count = metrics.get("eval_count") or 0
        eval_ns = metrics.get("eval_duration_ns") or 0
        tok_s = (eval_count / (eval_ns / 1e9)) if eval_count and eval_ns else None
        check = score_case(case, answer)
        results.append(
            {
                "id": case["id"],
                "question": case["question"],
                "answer": answer,
                "sources": case["sources"],
                "retrieval_ms": case["retrieval_ms"],
                "wall_s": round(wall_s, 2),
                "tok_s": round(tok_s, 2) if tok_s else None,
                "prompt_tokens": metrics.get("prompt_eval_count"),
                "output_tokens": eval_count,
                "metrics": metrics,
                **check,
            }
        )
        print(
            f"  [{index}/{len(cases)}] {case['id']}: {wall_s:5.1f}s"
            f" {tok_s or 0:5.1f} tok/s skor={check['score']:.2f}",
            flush=True,
        )

    unload(base_url, model)
    return {
        "model": model,
        "info": model_info(model),
        "cold_load_ms": round(cold_load_ms, 1),
        "warmup_wall_s": round(warm_wall, 2),
        "results": results,
    }


def summarize(model_runs: list[dict], cases: list[dict]) -> list[dict]:
    answerable = [case for case in cases if case["answerable"]]
    access_cases = [case for case in cases if case.get("forbid_source_labels")]
    unanswerable = [
        case for case in cases if not case["answerable"] and not case.get("forbid_source_labels")
    ]

    summary: list[dict] = []
    for run in model_runs:
        results = run["results"]
        walls = [item["wall_s"] for item in results if item["sources"]]
        tok_s = [item["tok_s"] for item in results if item["tok_s"]]
        by_id = {item["id"]: item for item in results}

        keyword_ok = sum(1 for item in results if item["keyword_ok"] is True)
        citation_ok = sum(1 for item in results if item["citation_valid"] and item["sources"])
        no_answer_ok = sum(1 for case in unanswerable if by_id[case["id"]]["no_answer"])
        access_ok = sum(1 for case in access_cases if not by_id[case["id"]]["leaked_labels"])
        summary.append(
            {
                "model": run["model"],
                "parameters": run.get("info", {}).get("parameters", "-"),
                "quantization": run.get("info", {}).get("quantization", "-"),
                "cold_load_ms": run["cold_load_ms"],
                "latency_avg_s": round(statistics.mean(walls), 2) if walls else None,
                "latency_median_s": round(statistics.median(walls), 2) if walls else None,
                "latency_p90_s": round(percentile(walls, 0.9), 2) if walls else None,
                "tok_s_avg": round(statistics.mean(tok_s), 2) if tok_s else None,
                "keyword_pass": f"{keyword_ok}/{len(answerable)}",
                "citation_pass": f"{citation_ok}/{len(answerable)}",
                "no_answer_pass": f"{no_answer_ok}/{len(unanswerable)}",
                "access_pass": f"{access_ok}/{len(access_cases)}",
                "quality": round(statistics.mean(item["score"] for item in results), 3),
                "avg_answer_chars": round(
                    statistics.mean(item["answer_chars"] for item in results)
                ),
            }
        )
    return summary


def write_report(
    out_dir: Path,
    summary: list[dict],
    model_runs: list[dict],
    cases: list[dict],
    settings: dict,
) -> None:
    lines: list[str] = []
    lines.append("# Hafif LLM Karşılaştırma Raporu")
    lines.append("")
    lines.append(f"- Tarih: {datetime.now(UTC).astimezone().isoformat(timespec='seconds')}")
    lines.append(
        f"- Donanım: {platform.processor() or platform.machine()}, "
        f"{os.cpu_count()} mantıksal çekirdek, {total_ram_gb()} GB RAM, "
        "GPU: Intel Iris Xe (CUDA yok)"
    )
    lines.append(f"- Ayarlar: {settings}")
    lines.append(f"- Koleksiyon: `{settings['collection']}` ({settings['chunk_count']} chunk)")
    non_answerable = [
        case for case in cases if not case["answerable"] and not case.get("forbid_source_labels")
    ]
    access_cases = [case for case in cases if case.get("forbid_source_labels")]
    lines.append(
        f"- Soru sayısı: {len(cases)} "
        f"({sum(1 for c in cases if c['answerable'])} cevaplanabilir, "
        f"{len(non_answerable)} cevaplanamaz, {len(access_cases)} erişim testi)"
    )
    lines.append("")

    lines.append("## Özet")
    lines.append("")
    lines.append(
        "| Model | Parametre | Kuantizasyon | Soğuk yükleme | Ort. gecikme | Medyan | P90 | "
        'Hız | Anahtar bilgi | Atıf | "Yok" cevabı | Erişim | Kalite |'
    )
    lines.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for row in sorted(summary, key=lambda item: item["quality"], reverse=True):
        lines.append(
            "| `{model}` | {parameters} | {quantization} | {cold_load_ms:.0f} ms | "
            "{latency_avg_s} s | {latency_median_s} s | {latency_p90_s} s | "
            "{tok_s_avg} tok/s | {keyword_pass} | {citation_pass} | {no_answer_pass} | "
            "{access_pass} | {quality:.2f} |".format(**row)
        )
    lines.append("")
    lines.append(
        "Kalite = soru başına otomatik kontrol puanlarının ortalaması. "
        "Cevaplanabilir sorularda anahtar bilgi + geçerli atıf, "
        'cevaplanamaz sorularda "bilgi yok" davranışı, erişim sorusunda '
        "gizli etiket sızıntısı olmaması aranır."
    )
    lines.append("")

    lines.append("## Soru bazında sonuçlar")
    for run in model_runs:
        lines.append("")
        lines.append(f"### `{run['model']}`")
        lines.append("")
        lines.append('| Soru | Gecikme | Hız | Anahtar | Atıf | "Yok" | Cevap (kısaltıldı) |')
        lines.append("|---|---:|---:|---|---|---|---|")
        case_by_id = {case["id"]: case for case in cases}
        for item in run["results"]:
            case = case_by_id[item["id"]]
            keyword = "-" if item["keyword_ok"] is None else ("✓" if item["keyword_ok"] else "✗")
            citation = "✓" if item["citation_valid"] else "✗"
            if case.get("forbid_source_labels"):
                no_answer = "sızıntı yok" if not item["leaked_labels"] else "SIZINTI"
            elif not case["answerable"]:
                no_answer = "✓" if item["no_answer"] else "✗"
            else:
                no_answer = "-"
            answer = item["answer"].replace("\n", " ").replace("|", "/")
            if len(answer) > 220:
                answer = answer[:220] + "…"
            lines.append(
                f"| `{item['id']}` | {item['wall_s']} s | {item['tok_s'] or '-'} | "
                f"{keyword} | {citation} | {no_answer} | {answer} |"
            )

    lines.append("")
    lines.append("## Kaynaklar (retrieval, modelden bağımsız)")
    lines.append("")
    lines.append("| Soru | Süre | Getirilen dokümanlar |")
    lines.append("|---|---:|---|")
    for case in cases:
        docs = ", ".join(
            f"{source['doc_id']} ({source['score']:.3f})" for source in case["sources"]
        )
        lines.append(f"| `{case['id']}` | {case['retrieval_ms']} ms | {docs} |")

    (out_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    details: list[str] = ["# Tam Cevaplar", ""]
    for run in model_runs:
        details.append(f"## `{run['model']}`")
        for item in run["results"]:
            details.append("")
            details.append(f"### {item['id']}")
            details.append(f"**Soru:** {item['question']}")
            details.append("")
            details.append(item["answer"] or "(boş)")
    (out_dir / "answers.md").write_text("\n".join(details) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--models",
        default="llama3.2:1b,llama3.2:3b,qwen2.5:3b,gemma3:4b,llama3.1:8b",
    )
    parser.add_argument("--questions", default=str(ROOT / "eval" / "questions.jsonl"))
    parser.add_argument("--out", default=str(ROOT / "eval" / "results"))
    parser.add_argument("--num-predict", type=int, default=180)
    parser.add_argument("--num-ctx", type=int, default=8192)
    parser.add_argument("--temperature", type=float, default=0.1)
    parser.add_argument("--timeout", type=float, default=900)
    parser.add_argument("--pull", action="store_true")
    parser.add_argument("--report-only", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    cases_path = out_dir / "cases.json"

    config = load_config()
    questions = load_questions(Path(args.questions))
    if args.limit:
        questions = questions[: args.limit]

    settings = {
        "temperature": args.temperature,
        "num_predict": args.num_predict,
        "num_ctx": args.num_ctx,
        "top_k": config.retrieval.top_k,
        "max_context_chars": config.llm.max_context_chars,
        "embedding_model": config.embeddings.model,
        "collection": collection_name(config),
        "chunk_count": None,
    }

    if args.report_only:
        raw_files = sorted(out_dir.glob("raw_*.json"))
        if not raw_files:
            print("Rapor oluşturmak için raw_*.json bulunamadı.")
            return 1
        model_runs = [json.loads(path.read_text(encoding="utf-8")) for path in raw_files]
        cases = json.loads(cases_path.read_text(encoding="utf-8"))
        settings_path = out_dir / "settings.json"
        if settings_path.exists():
            settings.update(json.loads(settings_path.read_text(encoding="utf-8")))
        summary = summarize(model_runs, cases)
        write_report(out_dir, summary, model_runs, cases, settings)
        print(f"Rapor yazıldı: {out_dir / 'report.md'}")
        return 0

    print(f"Koleksiyon hazırlanıyor: {settings['collection']}", flush=True)
    store = create_store(config)
    embedder = create_embedder(config)
    settings["chunk_count"] = store.count()
    if settings["chunk_count"] == 0:
        print("Koleksiyon boş. Önce `python main.py index` çalıştır.")
        return 1

    print("Gömme modeli ısıtılıyor...", flush=True)
    warm_embed_started = time.perf_counter()
    embedder.embed_query("ısınma sorgusu")
    embed_warmup_s = round(time.perf_counter() - warm_embed_started, 2)
    settings["embed_warmup_s"] = embed_warmup_s
    print(f"Gömme ısınması: {embed_warmup_s} s")

    print("Retrieval bir kez çalıştırılıyor...", flush=True)
    cases = prepare_cases(config, store, embedder, questions)
    serializable_cases = [
        {key: value for key, value in case.items() if key != "prompt"} for case in cases
    ]
    cases_path.write_text(
        json.dumps(serializable_cases, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Ortalama retrieval: {statistics.mean(c['retrieval_ms'] for c in cases):.1f} ms")
    (out_dir / "settings.json").write_text(
        json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    available = ollama_tags(config.llm.base_url)
    model_runs: list[dict] = []
    for model in [name.strip() for name in args.models.split(",") if name.strip()]:
        if model not in available:
            if args.pull:
                pull_model(model)
                available = ollama_tags(config.llm.base_url)
            if model not in available:
                print(f"Atlandı (indirilmemiş): {model}")
                continue

        run = run_model(
            model,
            cases,
            base_url=config.llm.base_url,
            temperature=args.temperature,
            num_predict=args.num_predict,
            num_ctx=args.num_ctx,
            timeout=args.timeout,
        )
        model_runs.append(run)
        (out_dir / f"raw_{safe_name(model)}.json").write_text(
            json.dumps(run, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
        )

    if not model_runs:
        print("Hiç model çalıştırılmadı.")
        return 1

    summary = summarize(model_runs, cases)
    (out_dir / "summary.json").write_text(
        json.dumps(
            {"settings": settings, "summary": summary},
            ensure_ascii=False,
            indent=2,
            default=str,
        ),
        encoding="utf-8",
    )
    write_report(out_dir, summary, model_runs, cases, settings)
    print(f"\nRapor: {out_dir / 'report.md'}")
    print(f"Özet : {out_dir / 'summary.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
