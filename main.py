"""Command line entry point: index documents, ask questions, inspect the store."""

import argparse
import logging
import os
import sys
import warnings

from src.ingestion.access import DEPARTMENT_LABELS, AccessScope, InvalidScopeError
from src.llm.base import LLMError
from src.pipeline import answer_question, index_documents
from src.utils.config import Config, ConfigError, collection_name, load_config
from src.vectordb import create_store


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="internal-company-rag",
        description="Role-aware RAG assistant over internal company documents.",
    )
    parser.add_argument("--config", default="config.yaml", help="path to config.yaml")
    sub = parser.add_subparsers(dest="command", required=True)

    index = sub.add_parser("index", help="(re)build the vector collection")
    index.add_argument("--raw-dir", default=None, help="override ingestion.raw_dir")

    ask = sub.add_parser("ask", help="ask a question as a given user")
    ask.add_argument("question")
    ask.add_argument("--user", default="demo-user", help="user id (for logs)")
    ask.add_argument(
        "--department",
        required=True,
        choices=sorted(DEPARTMENT_LABELS),
        help="user's department; defines which documents are visible",
    )
    ask.add_argument(
        "--extra-label",
        action="append",
        default=[],
        help="extra access label granted to this user (repeatable), e.g. ik_gizli",
    )
    ask.add_argument("--show-context", action="store_true", help="print retrieved chunks")

    sub.add_parser("stats", help="show collection name and chunk count")
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_stdout()
    args = build_parser().parse_args(argv)
    try:
        config = load_config(args.config)
        _configure_logging(config)
        if args.command == "index":
            return _cmd_index(config, args.raw_dir)
        if args.command == "ask":
            return _cmd_ask(config, args)
        return _cmd_stats(config)
    except (ConfigError, InvalidScopeError, LLMError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _configure_logging(config: Config) -> None:
    """Our own logs at INFO, third-party download/HTTP noise at WARNING."""
    logging.basicConfig(
        level=config.app.log_level.upper(),
        format="%(levelname)s:%(name)s:%(message)s",
    )
    for noisy in ("httpx", "httpx2", "httpcore", "sentence_transformers"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    os.environ.setdefault("HF_HUB_VERBOSITY", "error")
    warnings.filterwarnings("ignore", message=".*unauthenticated requests.*")


def _configure_stdout() -> None:
    """Windows consoles default to a legacy code page, which mangles Turkish output."""
    if sys.platform == "win32" and sys.stdout.isatty():
        try:
            import ctypes

            ctypes.windll.kernel32.SetConsoleOutputCP(65001)
        except (AttributeError, OSError):
            pass
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass


def _cmd_index(config: Config, raw_dir: str | None) -> int:
    report = index_documents(config, raw_dir=raw_dir)
    print(f"collection : {report.collection}")
    print(f"documents  : {report.documents}")
    print(f"chunks     : {report.chunks}")
    if report.rejected:
        print(f"rejected   : {len(report.rejected)}")
        for name, reason in sorted(report.rejected.items()):
            print(f"  - {name}: {reason}")
    if report.unsupported:
        print(f"unsupported: {', '.join(report.unsupported)}")
    return 0


def _cmd_ask(config: Config, args: argparse.Namespace) -> int:
    scope = AccessScope(
        user_id=args.user,
        department=args.department,
        extra_labels=frozenset(args.extra_label),
    )
    result = answer_question(args.question, scope, config)
    print(result.answer)
    if result.sources:
        print("\nKaynaklar:")
        for number, hit in enumerate(result.sources, start=1):
            print(
                f"  [{number}] {hit.payload.get('title', hit.chunk_id)} "
                f"({hit.payload.get('doc_id', '?')}, skor {hit.score:.3f}, "
                f"erişim: {hit.access_label})"
            )
    if args.show_context:
        print("\n--- getirilen bağlam ---")
        for number, hit in enumerate(result.sources, start=1):
            print(f"\n[{number}] {hit.payload.get('text', '')}")
    return 0


def _cmd_stats(config: Config) -> int:
    store = create_store(config)
    print(f"provider   : {config.vectordb.provider}")
    print(f"collection : {collection_name(config)}")
    print(f"chunks     : {store.count()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
