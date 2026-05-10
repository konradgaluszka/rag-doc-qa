from __future__ import annotations

import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


class IngestionJobStatus:
    QUEUED = 'queued'
    PROCESSING = 'processing'
    COMPLETED = 'completed'
    FAILED = 'failed'


class DocumentStatus:
    QUEUED = 'queued'
    PROCESSING = 'processing'
    READY = 'ready'
    FAILED = 'failed'


@dataclass(slots=True)
class StoredObject:
    object_id: str
    original_filename: str
    stored_path: str
    content_type: str | None
    size_bytes: int
    checksum: str


class MetadataStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_schema(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS objects (
                    id TEXT PRIMARY KEY,
                    original_filename TEXT NOT NULL,
                    stored_path TEXT NOT NULL,
                    content_type TEXT,
                    size_bytes INTEGER NOT NULL,
                    checksum TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY,
                    object_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    chunk_count INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(object_id) REFERENCES objects(id)
                );

                CREATE TABLE IF NOT EXISTS ingestion_jobs (
                    id TEXT PRIMARY KEY,
                    document_id TEXT NOT NULL,
                    object_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    error_message TEXT,
                    ingested_chunks INTEGER,
                    requested_at TEXT NOT NULL,
                    started_at TEXT,
                    finished_at TEXT,
                    FOREIGN KEY(document_id) REFERENCES documents(id),
                    FOREIGN KEY(object_id) REFERENCES objects(id)
                );

                CREATE INDEX IF NOT EXISTS idx_ingestion_jobs_status_requested_at
                ON ingestion_jobs(status, requested_at);
                """
            )

    def create_ingestion_job(
        self,
        *,
        stored_object: StoredObject,
        source_path: str,
        title: str,
        file_type: str,
    ) -> dict[str, Any]:
        document_id = str(uuid4())
        job_id = str(uuid4())
        now = utcnow()

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO objects (id, original_filename, stored_path, content_type, size_bytes, checksum, created_at)
                VALUES (:id, :original_filename, :stored_path, :content_type, :size_bytes, :checksum, :created_at)
                """,
                {
                    'id': stored_object.object_id,
                    'original_filename': stored_object.original_filename,
                    'stored_path': stored_object.stored_path,
                    'content_type': stored_object.content_type,
                    'size_bytes': stored_object.size_bytes,
                    'checksum': stored_object.checksum,
                    'created_at': now,
                },
            )
            connection.execute(
                """
                INSERT INTO documents (id, object_id, title, source_path, file_type, status, chunk_count, created_at, updated_at)
                VALUES (:id, :object_id, :title, :source_path, :file_type, :status, 0, :created_at, :updated_at)
                """,
                {
                    'id': document_id,
                    'object_id': stored_object.object_id,
                    'title': title,
                    'source_path': source_path,
                    'file_type': file_type,
                    'status': DocumentStatus.QUEUED,
                    'created_at': now,
                    'updated_at': now,
                },
            )
            connection.execute(
                """
                INSERT INTO ingestion_jobs (id, document_id, object_id, status, requested_at)
                VALUES (:id, :document_id, :object_id, :status, :requested_at)
                """,
                {
                    'id': job_id,
                    'document_id': document_id,
                    'object_id': stored_object.object_id,
                    'status': IngestionJobStatus.QUEUED,
                    'requested_at': now,
                },
            )
        return self.get_job(job_id)

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    jobs.id AS job_id,
                    jobs.document_id,
                    jobs.object_id,
                    jobs.status,
                    jobs.error_message,
                    jobs.ingested_chunks,
                    jobs.requested_at,
                    jobs.started_at,
                    jobs.finished_at,
                    documents.title,
                    documents.source_path,
                    documents.file_type,
                    documents.chunk_count,
                    objects.original_filename,
                    objects.stored_path,
                    objects.content_type,
                    objects.size_bytes,
                    objects.checksum
                FROM ingestion_jobs AS jobs
                JOIN documents ON documents.id = jobs.document_id
                JOIN objects ON objects.id = jobs.object_id
                WHERE jobs.id = ?
                """,
                (job_id,),
            ).fetchone()
        return dict(row) if row is not None else None

    def claim_next_job(self) -> dict[str, Any] | None:
        with self._connect() as connection:
            connection.execute('BEGIN IMMEDIATE')
            row = connection.execute(
                """
                SELECT id
                FROM ingestion_jobs
                WHERE status = ?
                ORDER BY requested_at ASC
                LIMIT 1
                """,
                (IngestionJobStatus.QUEUED,),
            ).fetchone()
            if row is None:
                connection.commit()
                return None

            now = utcnow()
            job_id = row['id']
            connection.execute(
                """
                UPDATE ingestion_jobs
                SET status = ?, started_at = ?, error_message = NULL
                WHERE id = ? AND status = ?
                """,
                (IngestionJobStatus.PROCESSING, now, job_id, IngestionJobStatus.QUEUED),
            )
            connection.execute(
                """
                UPDATE documents
                SET status = ?, updated_at = ?
                WHERE id = (SELECT document_id FROM ingestion_jobs WHERE id = ?)
                """,
                (DocumentStatus.PROCESSING, now, job_id),
            )
            connection.commit()
        return self.get_job(job_id)

    def complete_job(
        self,
        *,
        job_id: str,
        title: str,
        source_path: str,
        file_type: str,
        chunk_count: int,
    ) -> None:
        now = utcnow()
        with self._connect() as connection:
            connection.execute(
                """
                UPDATE ingestion_jobs
                SET status = ?, ingested_chunks = ?, finished_at = ?
                WHERE id = ?
                """,
                (IngestionJobStatus.COMPLETED, chunk_count, now, job_id),
            )
            connection.execute(
                """
                UPDATE documents
                SET title = ?, source_path = ?, file_type = ?, chunk_count = ?, status = ?, updated_at = ?
                WHERE id = (SELECT document_id FROM ingestion_jobs WHERE id = ?)
                """,
                (title, source_path, file_type, chunk_count, DocumentStatus.READY, now, job_id),
            )

    def fail_job(self, job_id: str, error_message: str) -> None:
        now = utcnow()
        with self._connect() as connection:
            connection.execute(
                """
                UPDATE ingestion_jobs
                SET status = ?, error_message = ?, finished_at = ?
                WHERE id = ?
                """,
                (IngestionJobStatus.FAILED, error_message[:2000], now, job_id),
            )
            connection.execute(
                """
                UPDATE documents
                SET status = ?, updated_at = ?
                WHERE id = (SELECT document_id FROM ingestion_jobs WHERE id = ?)
                """,
                (DocumentStatus.FAILED, now, job_id),
            )

    def list_documents(self) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id AS document_id, title, source_path, file_type, chunk_count, status
                FROM documents
                ORDER BY created_at DESC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def get_object(self, object_id: str) -> StoredObject | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT id, original_filename, stored_path, content_type, size_bytes, checksum
                FROM objects
                WHERE id = ?
                """,
                (object_id,),
            ).fetchone()
        if row is None:
            return None
        return StoredObject(
            object_id=row['id'],
            original_filename=row['original_filename'],
            stored_path=row['stored_path'],
            content_type=row['content_type'],
            size_bytes=row['size_bytes'],
            checksum=row['checksum'],
        )
