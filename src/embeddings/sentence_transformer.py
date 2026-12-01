"""Local multilingual sentence-transformers embedder.

The model is loaded lazily: importing this module (and running the test suite)
does not require torch to be installed.
"""

import os
from collections.abc import Sequence

# E5 models are trained with task prefixes. Leaving them out costs accuracy,
# so they are applied automatically for any model name containing "e5".
QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "


class SentenceTransformerEmbedder:
    def __init__(
        self,
        model_name: str,
        device: str = "cpu",
        batch_size: int = 32,
    ) -> None:
        self.model_name = model_name
        self.batch_size = batch_size
        self._device = device
        self._model = None
        self._dimension: int | None = None

    @property
    def dimension(self) -> int:
        if self._dimension is None:
            self._load()
        assert self._dimension is not None
        return self._dimension

    @property
    def _use_prefixes(self) -> bool:
        return "e5" in self.model_name.casefold()

    def _load(self) -> None:
        if self._model is not None:
            return
        os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
        os.environ.setdefault("HF_HUB_VERBOSITY", "error")
        try:
            from transformers.utils import logging as hf_logging

            hf_logging.disable_progress_bar()
            hf_logging.set_verbosity_error()
        except ImportError:  # transformers is a sentence-transformers dependency
            pass
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise RuntimeError(
                "sentence-transformers is not installed. Run "
                "'pip install -r requirements.txt' or set "
                "embeddings.provider: hashing in config.yaml."
            ) from exc
        self._model = SentenceTransformer(self.model_name, device=self._device)
        getter = getattr(self._model, "get_embedding_dimension", None)
        if getter is None:  # sentence-transformers < 5.7
            getter = self._model.get_sentence_embedding_dimension
        self._dimension = int(getter())

    def _encode(self, texts: Sequence[str], prefix: str) -> list[list[float]]:
        self._load()
        assert self._model is not None
        prepared = [f"{prefix}{text}" for text in texts] if self._use_prefixes else list(texts)
        vectors = self._model.encode(
            prepared,
            batch_size=self.batch_size,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return [[float(value) for value in vector] for vector in vectors]

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return self._encode(texts, PASSAGE_PREFIX)

    def embed_query(self, text: str) -> list[float]:
        return self._encode([text], QUERY_PREFIX)[0]
