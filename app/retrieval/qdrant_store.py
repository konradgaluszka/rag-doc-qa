from __future__ import annotations

from collections import defaultdict
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models

from app.ingestion.metadata import Chunk
from app.retrieval.ids import qdrant_point_id


class QdrantStore:
    def __init__(self, url: str, collection_name: str) -> None:
        self.client = QdrantClient(url=url)
        self.collection_name = collection_name

    def is_ready(self) -> bool:
        try:
            self.client.get_collections()
        except Exception:
            return False
        return True

    def has_collection(self) -> bool:
        collections = {c.name for c in self.client.get_collections().collections}
        return self.collection_name in collections

    def ensure_collection(self, vector_size: int) -> None:
        if not self.has_collection():
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
            )

    def upsert_chunks(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        if not chunks or not vectors:
            return
        self.ensure_collection(len(vectors[0]))
        points = []
        for chunk, vector in zip(chunks, vectors, strict=True):
            payload = {
                'chunk_id': chunk.chunk_id,
                'document_id': chunk.document_id,
                'source_path': chunk.source_path,
                'file_type': chunk.file_type,
                'title': chunk.title,
                'text': chunk.text,
                'chunk_index': chunk.chunk_index,
                'page_number': chunk.page_number,
                'section_path': chunk.section_path,
                'tags': chunk.tags,
                'created_at': chunk.created_at,
            }
            points.append(models.PointStruct(id=qdrant_point_id(chunk.chunk_id), vector=vector, payload=payload))
        self.client.upsert(collection_name=self.collection_name, points=points)

    def search(
        self,
        query_vector: list[float],
        limit: int,
        query_filter: models.Filter | None,
        score_threshold: float | None,
    ) -> list[dict[str, Any]]:
        if not self.has_collection():
            return []
        hits = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=query_filter,
            limit=limit,
            score_threshold=score_threshold,
            with_payload=True,
        ).points
        return [
            {
                'score': hit.score,
                'payload': hit.payload,
            }
            for hit in hits
        ]

    def list_documents(self) -> list[dict[str, Any]]:
        if not self.has_collection():
            return []
        scroll, _ = self.client.scroll(
            collection_name=self.collection_name,
            with_payload=True,
            limit=1000,
        )
        grouped: dict[str, dict[str, Any]] = defaultdict(lambda: {'chunk_count': 0})
        for point in scroll:
            payload = point.payload or {}
            doc = grouped[payload['document_id']]
            doc.update(
                document_id=payload['document_id'],
                title=payload.get('title', payload['document_id']),
                source_path=payload['source_path'],
                file_type=payload['file_type'],
            )
            doc['chunk_count'] += 1
        return list(grouped.values())
