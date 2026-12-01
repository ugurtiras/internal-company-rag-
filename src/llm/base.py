"""LLM client interface."""

from typing import Protocol


class LLMError(RuntimeError):
    """Raised when the model backend cannot produce an answer."""


class LLM(Protocol):
    def generate(self, system: str, user: str) -> str: ...


class StaticLLM:
    """Deterministic stand-in used by tests and for wiring checks without a model."""

    def __init__(self, response: str = "Bu bir test cevabıdır [1].") -> None:
        self.response = response
        self.calls: list[tuple[str, str]] = []

    def generate(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return self.response
