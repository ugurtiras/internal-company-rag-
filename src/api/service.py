"""Long-lived RAG service shared by the API layer.

Loading the embedder, the vector store and the LLM once per process keeps the
API fast: only the first request pays the model-loading cost.
"""

from dataclasses import dataclass

from src.embeddings import create_embedder
from src.embeddings.base import Embedder
from src.ingestion.access import AccessScope
from src.llm import create_llm
from src.llm.base import LLM
from src.pipeline import Answer, answer_question
from src.utils.config import Config, collection_name, load_config
from src.vectordb import create_store
from src.vectordb.base import VectorStore


@dataclass
class RagService:
    config: Config
    store: VectorStore
    embedder: Embedder
    llm: LLM

    @classmethod
    def from_config(cls, config: Config | None = None) -> "RagService":
        config = config or load_config()
        return cls(
            config=config,
            store=create_store(config),
            embedder=create_embedder(config),
            llm=create_llm(config),
        )

    def ask(self, question: str, scope: AccessScope) -> Answer:
        return answer_question(
            question,
            scope,
            self.config,
            store=self.store,
            embedder=self.embedder,
            llm=self.llm,
        )

    def chunks(self) -> int:
        """Chunk count, or 0 when the collection has not been built yet."""
        try:
            return self.store.count()
        except Exception:  # missing collection raises a backend-specific error
            return 0

    def stats(self) -> dict:
        return {
            "collection": collection_name(self.config),
            "provider": self.config.vectordb.provider,
            "embedding_model": self.config.embeddings.model,
            "llm_model": self.config.llm.model,
            "chunks": self.chunks(),
        }

    def close(self) -> None:
        close = getattr(self.store, "close", None)
        if close is not None:
            close()
