from __future__ import annotations

from pathlib import Path

from fastapi import UploadFile

from app.core.exceptions import IngestionError
from app.ingestion.loader import SUPPORTED_EXTENSIONS
from app.persistence.metadata_store import MetadataStore
from app.storage.object_store import LocalObjectStore


class IngestionAPIService:
    def __init__(self, metadata_store: MetadataStore, object_store: LocalObjectStore) -> None:
        self.metadata_store = metadata_store
        self.object_store = object_store

    async def submit_uploads(self, files: list[UploadFile]) -> list[dict]:
        jobs = []
        for file in files:
            filename = file.filename or 'upload.bin'
            self._validate_extension(filename)
            data = await file.read()
            if not data:
                raise IngestionError(f'Empty upload: {filename}')
            stored_object = self.object_store.save_bytes(filename, data, content_type=file.content_type)
            jobs.append(
                self.metadata_store.create_ingestion_job(
                    stored_object=stored_object,
                    source_path=filename,
                    title=Path(filename).stem,
                    file_type=Path(filename).suffix.lstrip('.').lower(),
                )
            )
        return jobs

    def submit_folder(self, folder: Path, recursive: bool = True) -> list[dict]:
        iterator = folder.rglob('*') if recursive else folder.glob('*')
        jobs = []
        for path in iterator:
            if not path.is_file():
                continue
            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue
            stored_object = self.object_store.copy_from_path(path)
            jobs.append(
                self.metadata_store.create_ingestion_job(
                    stored_object=stored_object,
                    source_path=str(path),
                    title=path.stem,
                    file_type=path.suffix.lstrip('.').lower(),
                )
            )
        return jobs

    def get_job(self, job_id: str) -> dict | None:
        return self.metadata_store.get_job(job_id)

    def list_documents(self) -> list[dict]:
        return self.metadata_store.list_documents()

    @staticmethod
    def _validate_extension(filename: str) -> None:
        if Path(filename).suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise IngestionError(f'Unsupported file type: {Path(filename).suffix}')
