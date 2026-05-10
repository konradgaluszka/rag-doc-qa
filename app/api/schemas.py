from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class IngestFolderRequest(BaseModel):
    folder_path: str
    recursive: bool = True


class MetadataFilters(BaseModel):
    file_types: list[str] | None = None
    document_ids: list[str] | None = None
    tags: list[str] | None = None
    title_contains: str | None = None
    section_prefix: str | None = None
    page_from: int | None = None
    page_to: int | None = None
    created_after: datetime | None = None
    created_before: datetime | None = None


class QueryRequest(BaseModel):
    question: str = Field(min_length=3)
    filters: MetadataFilters | None = None
    top_k: int | None = Field(default=None, ge=1, le=20)
    debug: bool = False


class Citation(BaseModel):
    document_id: str
    source_path: str
    title: str | None = None
    page_number: int | None = None
    section_path: str | None = None
    chunk_id: str
    excerpt: str


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]
    retrieval: dict[str, Any] | None = None


class DocumentSummary(BaseModel):
    document_id: str
    title: str
    source_path: str
    file_type: str
    chunk_count: int
    status: str | None = None


class IngestResponse(BaseModel):
    ingested_documents: int
    ingested_chunks: int
    documents: list[DocumentSummary]


class IngestionJobSubmission(BaseModel):
    job_id: str
    document_id: str
    status: str
    source_path: str
    requested_at: datetime


class IngestionSubmissionResponse(BaseModel):
    jobs: list[IngestionJobSubmission]


class IngestionJobStatusResponse(BaseModel):
    job_id: str
    document_id: str
    status: str
    source_path: str
    title: str
    file_type: str
    error_message: str | None = None
    ingested_chunks: int | None = None
    requested_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
