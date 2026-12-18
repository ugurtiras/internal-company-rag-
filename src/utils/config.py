"""Load and validate config.yaml. Environment variables override file values."""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG_PATH = Path("config.yaml")


class ConfigError(ValueError):
    """Raised when configuration is missing, unknown or out of range."""


@dataclass(frozen=True)
class AppConfig:
    log_level: str = "INFO"
    data_dir: str = "data"


@dataclass(frozen=True)
class IngestionConfig:
    raw_dir: str = "data/raw"


@dataclass(frozen=True)
class ChunkingConfig:
    strategy: str = "heading"
    max_words: int = 180
    overlap_words: int = 30
    min_words: int = 25


@dataclass(frozen=True)
class EmbeddingsConfig:
    provider: str = "sentence_transformers"
    model: str = "intfloat/multilingual-e5-base"
    batch_size: int = 32
    device: str = "cpu"
    dimension: int = 512


@dataclass(frozen=True)
class VectorDbConfig:
    provider: str = "qdrant"
    url: str = "http://localhost:6333"
    collection_prefix: str = "company_docs"
    distance: str = "cosine"


@dataclass(frozen=True)
class RetrievalConfig:
    top_k: int = 5
    score_threshold: float = 0.0


@dataclass(frozen=True)
class LlmConfig:
    provider: str = "ollama"
    base_url: str = "http://localhost:11434"
    model: str = "llama3.1:8b"
    temperature: float = 0.1
    timeout_s: float = 120.0
    max_context_chars: int = 6000


@dataclass(frozen=True)
class Config:
    app: AppConfig = field(default_factory=AppConfig)
    ingestion: IngestionConfig = field(default_factory=IngestionConfig)
    chunking: ChunkingConfig = field(default_factory=ChunkingConfig)
    embeddings: EmbeddingsConfig = field(default_factory=EmbeddingsConfig)
    vectordb: VectorDbConfig = field(default_factory=VectorDbConfig)
    retrieval: RetrievalConfig = field(default_factory=RetrievalConfig)
    llm: LlmConfig = field(default_factory=LlmConfig)


# (environment variable, section, field)
ENV_OVERRIDES: tuple[tuple[str, str, str], ...] = (
    ("RAG_LOG_LEVEL", "app", "log_level"),
    ("RAG_RAW_DIR", "ingestion", "raw_dir"),
    ("RAG_EMBEDDING_MODEL", "embeddings", "model"),
    ("RAG_EMBEDDING_PROVIDER", "embeddings", "provider"),
    ("RAG_VECTORDB_PROVIDER", "vectordb", "provider"),
    ("RAG_QDRANT_URL", "vectordb", "url"),
    ("RAG_LLM_BASE_URL", "llm", "base_url"),
    ("RAG_LLM_MODEL", "llm", "model"),
)

VALID_STRATEGIES = {"heading", "fixed"}
VALID_EMBEDDING_PROVIDERS = {"sentence_transformers", "hashing"}
VALID_VECTORDB_PROVIDERS = {"qdrant", "memory"}
VALID_DISTANCES = {"cosine", "dot", "euclid"}
VALID_LLM_PROVIDERS = {"ollama"}


def load_config(path: Path | str = DEFAULT_CONFIG_PATH) -> Config:
    """Read the YAML file (optional) and apply environment overrides."""
    _load_dotenv()
    raw: dict[str, Any] = {}
    path = Path(path)
    if path.exists():
        loaded = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(loaded, dict):
            raise ConfigError(f"{path}: top level must be a mapping")
        raw = loaded

    for env_name, section, field_name in ENV_OVERRIDES:
        value = os.environ.get(env_name)
        if value:
            raw.setdefault(section, {})[field_name] = value

    config = Config(
        app=_section(AppConfig, raw, "app"),
        ingestion=_section(IngestionConfig, raw, "ingestion"),
        chunking=_section(ChunkingConfig, raw, "chunking"),
        embeddings=_section(EmbeddingsConfig, raw, "embeddings"),
        vectordb=_section(VectorDbConfig, raw, "vectordb"),
        retrieval=_section(RetrievalConfig, raw, "retrieval"),
        llm=_section(LlmConfig, raw, "llm"),
    )
    if raw:
        raise ConfigError(f"unknown config sections: {sorted(raw)}")
    _validate(config)
    return config


def _load_dotenv(path: Path = Path(".env")) -> None:
    """Minimal .env reader: KEY=VALUE lines, existing environment wins."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _section(cls: type, raw: dict[str, Any], name: str) -> Any:
    data = raw.pop(name, {})
    if not isinstance(data, dict):
        raise ConfigError(f"{name}: must be a mapping")
    defaults = cls()
    known = set(defaults.__dataclass_fields__)
    unknown = set(data) - known
    if unknown:
        raise ConfigError(f"{name}: unknown keys {sorted(unknown)}")
    values = {}
    for key in known:
        if key not in data:
            continue
        expected = type(getattr(defaults, key))
        try:
            values[key] = _coerce(data[key], expected, f"{name}.{key}")
        except (TypeError, ValueError) as exc:
            raise ConfigError(str(exc)) from exc
    return cls(**values)


def _coerce(value: Any, expected: type, where: str) -> Any:
    if expected is bool:
        if isinstance(value, bool):
            return value
        raise TypeError(f"{where}: expected a boolean")
    if expected is int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{where}: expected an integer")
        return value
    if expected is float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{where}: expected a number")
        return float(value)
    if expected is str:
        if not isinstance(value, str) or not value.strip():
            raise TypeError(f"{where}: expected a non-empty string")
        return value.strip()
    return value


def _validate(config: Config) -> None:
    c = config.chunking
    if c.strategy not in VALID_STRATEGIES:
        raise ConfigError(f"chunking.strategy: must be one of {sorted(VALID_STRATEGIES)}")
    if c.max_words <= 0:
        raise ConfigError("chunking.max_words: must be positive")
    if not 0 <= c.overlap_words < c.max_words:
        raise ConfigError("chunking.overlap_words: must be in [0, max_words)")
    if c.min_words < 0:
        raise ConfigError("chunking.min_words: must not be negative")

    if config.embeddings.provider not in VALID_EMBEDDING_PROVIDERS:
        raise ConfigError("embeddings.provider: unknown provider")
    if config.embeddings.batch_size <= 0:
        raise ConfigError("embeddings.batch_size: must be positive")
    if config.embeddings.dimension <= 0:
        raise ConfigError("embeddings.dimension: must be positive")

    if config.vectordb.provider not in VALID_VECTORDB_PROVIDERS:
        raise ConfigError("vectordb.provider: unknown provider")
    if config.vectordb.distance not in VALID_DISTANCES:
        raise ConfigError(f"vectordb.distance: must be one of {sorted(VALID_DISTANCES)}")

    if config.retrieval.top_k <= 0:
        raise ConfigError("retrieval.top_k: must be positive")

    if config.llm.provider not in VALID_LLM_PROVIDERS:
        raise ConfigError("llm.provider: unknown provider")
    if config.llm.max_context_chars <= 0:
        raise ConfigError("llm.max_context_chars: must be positive")


_SAFE = re.compile(r"[^a-z0-9]+")


def collection_name(config: Config) -> str:
    """Collection name encodes model and chunk settings, so config changes never mix vectors."""
    model = config.embeddings.model.rsplit("/", 1)[-1].lower()
    parts = (
        config.vectordb.collection_prefix,
        config.embeddings.provider,
        model,
        config.chunking.strategy,
        f"w{config.chunking.max_words}",
        f"o{config.chunking.overlap_words}",
    )
    return _SAFE.sub("_", "_".join(parts).lower()).strip("_")
