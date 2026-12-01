"""LLM factory."""

from src.llm.base import LLM, LLMError, StaticLLM
from src.llm.ollama import OllamaLLM
from src.utils.config import Config


def create_llm(config: Config) -> LLM:
    cfg = config.llm
    if cfg.provider == "ollama":
        return OllamaLLM(
            model=cfg.model,
            base_url=cfg.base_url,
            temperature=cfg.temperature,
            timeout_s=cfg.timeout_s,
        )
    raise ValueError(f"unknown llm provider: {cfg.provider}")


__all__ = ["LLM", "LLMError", "OllamaLLM", "StaticLLM", "create_llm"]
