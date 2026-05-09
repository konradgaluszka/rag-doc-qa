from __future__ import annotations

import logging
from dataclasses import dataclass

from fastapi import Request

from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.ingestion.chunker import Chunker
from app.ingestion.embedder import Embedder
from app.ingestion.indexer import Indexer
from app.ingestion.loader import Loader
from app.llm.mock_provider import MockLLMProvider
from app.llm.openai_provider import OpenAIProvider
from app.qa.answerer import Answerer
from app.retrieval.qdrant_store import QdrantStore
from app.retrieval.reranker import Reranker
from app.retrieval.retriever import Retriever

logger = logging.getLogger(__name__)


@dataclass
class Services:
    settings: Settings
    store: QdrantStore
    loader: Loader
    indexer: Indexer
    retriever: Retriever
    answerer: Answerer


def build_services() -> Services:
    settings = get_settings()
    configure_logging(settings.log_level)
    store = QdrantStore(settings.qdrant_url, settings.qdrant_collection)
    chunker = Chunker(settings)
    loader = Loader(chunker)
    embedder = Embedder(settings)
    indexer = Indexer(store, embedder)
    reranker = Reranker(settings)
    retriever = Retriever(settings, store, embedder, reranker)

    if settings.llm_provider == 'openai':
        if not settings.openai_api_key:
            raise ValueError('OPENAI_API_KEY must be set when LLM_PROVIDER=openai')
        llm = OpenAIProvider(settings)
    elif settings.llm_provider == 'mock':
        llm = MockLLMProvider()
    else:
        raise ValueError(f'Unsupported LLM_PROVIDER: {settings.llm_provider}')

    answerer = Answerer(llm, strict_grounding=settings.strict_grounded_answering)
    logger.info('Services initialized')
    return Services(settings, store, loader, indexer, retriever, answerer)


def get_services(request: Request) -> Services:
    return request.app.state.services
