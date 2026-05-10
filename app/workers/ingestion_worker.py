from __future__ import annotations

import logging
from pathlib import Path

from app.ingestion.indexer import Indexer
from app.ingestion.loader import Loader
from app.persistence.metadata_store import MetadataStore

logger = logging.getLogger(__name__)


class IngestionWorker:
    def __init__(self, metadata_store: MetadataStore, loader: Loader, indexer: Indexer) -> None:
        self.metadata_store = metadata_store
        self.loader = loader
        self.indexer = indexer

    def run_once(self) -> bool:
        job = self.metadata_store.claim_next_job()
        if job is None:
            return False

        logger.info('Processing ingestion job %s for document %s', job['job_id'], job['document_id'])
        try:
            summary, chunks = self.loader.load_file(
                Path(job['stored_path']),
                document_id=job['document_id'],
                source_path=job['source_path'],
                title=job['title'],
            )
            self.indexer.index_chunks(chunks)
            self.metadata_store.complete_job(
                job_id=job['job_id'],
                title=summary['title'],
                source_path=summary['source_path'],
                file_type=summary['file_type'],
                chunk_count=len(chunks),
            )
            logger.info('Completed ingestion job %s with %s chunks', job['job_id'], len(chunks))
        except Exception as exc:  # pragma: no cover - defensive runtime path
            logger.exception('Failed ingestion job %s', job['job_id'])
            self.metadata_store.fail_job(job['job_id'], str(exc))
        return True
