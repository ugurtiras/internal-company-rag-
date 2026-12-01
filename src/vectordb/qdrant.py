"""Qdrant backend, run in embedded/local mode (no server needed for the demo)."""

import uuid
from collections.abc import Sequence
from pathlib import Path

from src.vectordb.base import ACCESS_LABEL, SearchHit, VectorPoint, VectorStore

NAMESPACE = uuid.UUID("6f1d4b2e-6c1f-4a5e-9a1e-2b7c9d0f3a11")

_DISTANCES = {"cosine": "COSINE", "dot": "DOT", "euclid": "EUCLID"}


class QdrantVectorStore(VectorStore):
    def __init__(self, path: str | Path, collection: str, distance: str = "cosine") -> None:
        if distance not in _DISTANCES:
            raise ValueError(f"unsupported distance: {distance}")
        self.path = Path(path)
        self.collection = collection
        self.distance = distance
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from qdrant_client import QdrantClient
            except ImportError as exc:  # pragma: no cover - depends on environment
                raise RuntimeError(
                    "qdrant-client is not installed. Run 'pip install -r requirements.txt' "
                    "or set vectordb.provider: memory in config.yaml."
                ) from exc
            self.path.mkdir(parents=True, exist_ok=True)
            self._client = QdrantClient(path=str(self.path))
        return self._client

    def recreate(self, dimension: int) -> None:
        from qdrant_client.models import Distance, VectorParams

        client = self._get_client()
        if client.collection_exists(self.collection):
            client.delete_collection(self.collection)
        client.create_collection(
            collection_name=self.collection,
            vectors_config=VectorParams(
                size=dimension,
                distance=getattr(Distance, _DISTANCES[self.distance]),
            ),
        )

    def upsert(self, points: Sequence[VectorPoint]) -> None:
        from qdrant_client.models import PointStruct

        client = self._get_client()
        client.upsert(
            collection_name=self.collection,
            points=[
                PointStruct(
                    id=str(uuid.uuid5(NAMESPACE, point.chunk_id)),
                    vector=point.vector,
                    payload={**point.payload, "chunk_id": point.chunk_id},
                )
                for point in points
            ],
        )

    def search(
        self,
        vector: list[float],
        allowed_labels: frozenset[str],
        limit: int,
        score_threshold: float = 0.0,
    ) -> list[SearchHit]:
        from qdrant_client.models import FieldCondition, Filter, MatchAny

        client = self._get_client()
        response = client.query_points(
            collection_name=self.collection,
            query=vector,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key=ACCESS_LABEL,
                        match=MatchAny(any=sorted(allowed_labels)),
                    )
                ]
            ),
            limit=limit,
            score_threshold=score_threshold or None,
            with_payload=True,
        )
        return [
            SearchHit(
                chunk_id=str((point.payload or {}).get("chunk_id", point.id)),
                score=float(point.score),
                payload=dict(point.payload or {}),
            )
            for point in response.points
        ]

    def count(self) -> int:
        return int(self._get_client().count(self.collection, exact=True).count)

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
