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
from app.persistence.metadata_store import MetadataStore
from app.qa.answerer import Answerer
from app.retrieval.qdrant_store import QdrantStore
from app.retrieval.reranker import Reranker
from app.retrieval.retriever import Retriever
from app.services.ingestion_api import IngestionAPIService
from app.storage.object_store import LocalObjectStore
from app.workers.ingestion_worker import IngestionWorker

logger = logging.getLogger(__name__)


@dataclass
class ApiServices:
    settings: Settings
    store: QdrantStore
    retriever: Retriever
    answerer: Answerer
    metadata_store: MetadataStore
    object_store: LocalObjectStore
    ingestion_api: IngestionAPIService


@dataclass
class WorkerServices:
    settings: Settings
    store: QdrantStore
    loader: Loader
    indexer: Indexer
    metadata_store: MetadataStore
    object_store: LocalObjectStore
    ingestion_worker: IngestionWorker


def _build_base_dependencies() -> tuple[Settings, MetadataStore, LocalObjectStore, QdrantStore, Loader, Indexer, Retriever]:
    settings = get_settings()
    configure_logging(settings.log_level)
    metadata_store = MetadataStore(settings.metadata_db_path)
    object_store = LocalObjectStore(settings.object_store_dir)
    store = QdrantStore(settings.qdrant_url, settings.qdrant_collection)
    chunker = Chunker(settings)
    loader = Loader(chunker)
    embedder = Embedder(settings)
    indexer = Indexer(store, embedder)
    reranker = Reranker(settings)
    retriever = Retriever(settings, store, embedder, reranker)
    return settings, metadata_store, object_store, store, loader, indexer, retriever


def build_api_services() -> ApiServices:
    settings, metadata_store, object_store, store, _loader, _indexer, retriever = _build_base_dependencies()
    if settings.llm_provider == 'openai':
        if not settings.openai_api_key:
            raise ValueError('OPENAI_API_KEY must be set when LLM_PROVIDER=openai')
        llm = OpenAIProvider(settings)
    elif settings.llm_provider == 'mock':
        llm = MockLLMProvider()
    else:
        raise ValueError(f'Unsupported LLM_PROVIDER: {settings.llm_provider}')

    answerer = Answerer(llm, strict_grounding=settings.strict_grounded_answering)
    ingestion_api = IngestionAPIService(metadata_store, object_store)
    logger.info('Services initialized')
    return ApiServices(settings, store, retriever, answerer, metadata_store, object_store, ingestion_api)


def build_worker_services() -> WorkerServices:
    settings, metadata_store, object_store, store, loader, indexer, _retriever = _build_base_dependencies()
    ingestion_worker = IngestionWorker(metadata_store, loader, indexer)
    logger.info('Worker services initialized')
    return WorkerServices(settings, store, loader, indexer, metadata_store, object_store, ingestion_worker)


def build_services() -> ApiServices:
    return build_api_services()


def get_api_services(request: Request) -> ApiServices:
    return request.app.state.services
