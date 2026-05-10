from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status

from app.api.schemas import IngestFolderRequest, IngestionJobSubmission, IngestionJobStatusResponse, IngestionSubmissionResponse
from app.core.exceptions import IngestionError
from app.core.services import ApiServices, get_api_services

router = APIRouter(prefix='/ingest', tags=['ingest'])


@router.post('/folder', response_model=IngestionSubmissionResponse, status_code=status.HTTP_202_ACCEPTED)
def ingest_folder(
    payload: IngestFolderRequest,
    services: ApiServices = Depends(get_api_services),
) -> IngestionSubmissionResponse:
    folder = Path(payload.folder_path)
    if not folder.exists():
        raise HTTPException(status_code=404, detail='Folder not found')
    jobs = services.ingestion_api.submit_folder(folder, recursive=payload.recursive)
    return IngestionSubmissionResponse(jobs=[IngestionJobSubmission(**job) for job in jobs])


@router.post('/files', response_model=IngestionSubmissionResponse, status_code=status.HTTP_202_ACCEPTED)
async def ingest_files(
    files: list[UploadFile],
    services: ApiServices = Depends(get_api_services),
) -> IngestionSubmissionResponse:
    try:
        jobs = await services.ingestion_api.submit_uploads(files)
    except IngestionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return IngestionSubmissionResponse(jobs=[IngestionJobSubmission(**job) for job in jobs])
