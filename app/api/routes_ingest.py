from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from app.api.schemas import DocumentSummary, IngestFolderRequest, IngestResponse
from app.core.services import get_services

router = APIRouter(prefix='/ingest', tags=['ingest'])


@router.post('/folder', response_model=IngestResponse)
def ingest_folder(payload: IngestFolderRequest, services=Depends(get_services)) -> IngestResponse:
    folder = Path(payload.folder_path)
    if not folder.exists():
        raise HTTPException(status_code=404, detail='Folder not found')
    documents, chunks = services.loader.load_folder(folder, recursive=payload.recursive)
    services.indexer.index_chunks(chunks)
    return IngestResponse(
        ingested_documents=len(documents),
        ingested_chunks=len(chunks),
        documents=[DocumentSummary(**document) for document in documents],
    )


@router.post('/files', response_model=IngestResponse)
async def ingest_files(files: list[UploadFile], services=Depends(get_services)) -> IngestResponse:
    saved_paths: list[Path] = []
    for file in files:
        destination = services.settings.upload_dir / file.filename
        destination.write_bytes(await file.read())
        saved_paths.append(destination)
    docs = []
    chunks = []
    for path in saved_paths:
        summary, file_chunks = services.loader.load_file(path)
        docs.append(summary)
        chunks.extend(file_chunks)
    services.indexer.index_chunks(chunks)
    return IngestResponse(
        ingested_documents=len(docs),
        ingested_chunks=len(chunks),
        documents=[DocumentSummary(**document) for document in docs],
    )
