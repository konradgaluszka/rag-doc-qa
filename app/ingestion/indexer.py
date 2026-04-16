from __future__ import annotations

from app.ingestion.embedder import Embedder
from app.ingestion.metadata import Chunk
from app.retrieval.qdrant_store import QdrantStore


class Indexer:
    def __init__(self, store: QdrantStore, embedder: Embedder) -> None:
        self.store = store
        self.embedder = embedder

    def index_chunks(self, chunks: list[Chunk]) -> int:
        vectors = self.embedder.embed_texts([chunk.text for chunk in chunks])
        self.store.upsert_chunks(chunks, vectors)
        return len(chunks)
