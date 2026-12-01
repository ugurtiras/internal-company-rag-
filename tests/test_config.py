from pathlib import Path

import pytest

from src.utils.config import ConfigError, collection_name, load_config


def write_config(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "config.yaml"
    path.write_text(body, encoding="utf-8")
    return path


def test_missing_file_uses_defaults(tmp_path: Path) -> None:
    config = load_config(tmp_path / "does-not-exist.yaml")

    assert config.chunking.strategy == "heading"
    assert config.retrieval.top_k == 5


def test_values_from_yaml_override_defaults(tmp_path: Path) -> None:
    path = write_config(tmp_path, "chunking:\n  max_words: 90\n  overlap_words: 10\n")

    config = load_config(path)

    assert config.chunking.max_words == 90
    assert config.chunking.overlap_words == 10
    assert config.chunking.min_words == 25


def test_unknown_section_is_rejected(tmp_path: Path) -> None:
    path = write_config(tmp_path, "retrieval:\n  top_k: 3\nchunkingg:\n  max_words: 10\n")

    with pytest.raises(ConfigError, match="unknown config sections"):
        load_config(path)


def test_unknown_key_is_rejected(tmp_path: Path) -> None:
    path = write_config(tmp_path, "retrieval:\n  top_k: 3\n  topp: 0.9\n")

    with pytest.raises(ConfigError, match="unknown keys"):
        load_config(path)


def test_invalid_values_are_rejected(tmp_path: Path) -> None:
    path = write_config(tmp_path, "chunking:\n  strategy: magical\n")

    with pytest.raises(ConfigError, match="chunking.strategy"):
        load_config(path)


def test_overlap_must_be_smaller_than_max_words(tmp_path: Path) -> None:
    path = write_config(tmp_path, "chunking:\n  max_words: 100\n  overlap_words: 100\n")

    with pytest.raises(ConfigError, match="overlap_words"):
        load_config(path)


def test_environment_overrides_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = write_config(tmp_path, "llm:\n  model: from-file\n")
    monkeypatch.setenv("RAG_LLM_MODEL", "from-env")

    config = load_config(path)

    assert config.llm.model == "from-env"


def test_collection_name_encodes_model_and_chunking(tmp_path: Path) -> None:
    path = write_config(
        tmp_path,
        "embeddings:\n  model: intfloat/multilingual-e5-base\n"
        "chunking:\n  max_words: 120\n  overlap_words: 20\n",
    )

    name = collection_name(load_config(path))

    assert name == "company_docs_sentence_transformers_multilingual_e5_base_heading_w120_o20"
