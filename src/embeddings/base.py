"""Embedding providers expose one small interface: text in, vector out."""

from collections.abc import Sequence
from typing import Protocol


class Embedder(Protocol):
    """Anything that can turn text into vectors of a known dimension."""

    @property
    def dimension(self) -> int: ...

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...
