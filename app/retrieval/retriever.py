from __future__ import annotations

from app.api.schemas import MetadataFilters
from app.core.config import Settings
from app.ingestion.embedder import Embedder
from app.retrieval.context_builder import deduplicate_candidates
from app.retrieval.diagnostics import summarize_retrieval
from app.retrieval.filters import FilterBuilder
from app.retrieval.qdrant_store import QdrantStore
from app.retrieval.reranker import Reranker


class Retriever:
    def __init__(self, settings: Settings, store: QdrantStore, embedder: Embedder, reranker: Reranker) -> None:
        self.settings = settings
        self.store = store
        self.embedder = embedder
        self.reranker = reranker

    def retrieve(self, question: str, filters: MetadataFilters | None = None, top_k: int | None = None) -> tuple[list[dict], dict]:
        vector = self.embedder.embed_query(question)
        query_filter = FilterBuilder.build(filters)
        initial = self.store.search(
            query_vector=vector,
            limit=self.settings.retrieval_top_n,
            query_filter=query_filter,
            score_threshold=self.settings.min_vector_score,
        )
        reranked = self.reranker.rerank(question, initial)
        limited = deduplicate_candidates(reranked, top_k or self.settings.rerank_top_k)
        diagnostics = summarize_retrieval(limited, filters_applied=query_filter is not None)
        return limited, diagnostics
