from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas import IngestionJobStatusResponse
from app.core.services import ApiServices, get_api_services

router = APIRouter(prefix='/ingestion/jobs', tags=['ingestion-jobs'])


@router.get('/{job_id}', response_model=IngestionJobStatusResponse)
def get_ingestion_job(job_id: str, services: ApiServices = Depends(get_api_services)) -> IngestionJobStatusResponse:
    job = services.ingestion_api.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail='Job not found')
    return IngestionJobStatusResponse(**job)
