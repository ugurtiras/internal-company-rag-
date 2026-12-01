"""Embedder factory. Config is the only place the provider is chosen."""

from src.embeddings.base import Embedder
from src.embeddings.hashing import HashingEmbedder
from src.embeddings.sentence_transformer import SentenceTransformerEmbedder
from src.utils.config import Config


def create_embedder(config: Config) -> Embedder:
    cfg = config.embeddings
    if cfg.provider == "hashing":
        return HashingEmbedder(dimension=cfg.dimension)
    if cfg.provider == "sentence_transformers":
        return SentenceTransformerEmbedder(
            model_name=cfg.model,
            device=cfg.device,
            batch_size=cfg.batch_size,
        )
    raise ValueError(f"unknown embeddings provider: {cfg.provider}")


__all__ = ["Embedder", "HashingEmbedder", "SentenceTransformerEmbedder", "create_embedder"]
