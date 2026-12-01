"""Vector store factory. Collection name comes from the config fingerprint."""

from src.utils.config import Config, collection_name
from src.vectordb.base import SearchHit, VectorPoint, VectorStore
from src.vectordb.memory import MemoryVectorStore
from src.vectordb.qdrant import QdrantVectorStore


def create_store(config: Config) -> VectorStore:
    cfg = config.vectordb
    name = collection_name(config)
    if cfg.provider == "memory":
        return MemoryVectorStore()
    if cfg.provider == "qdrant":
        return QdrantVectorStore(path=cfg.path, collection=name, distance=cfg.distance)
    raise ValueError(f"unknown vectordb provider: {cfg.provider}")


__all__ = [
    "MemoryVectorStore",
    "QdrantVectorStore",
    "SearchHit",
    "VectorPoint",
    "VectorStore",
    "create_store",
]
