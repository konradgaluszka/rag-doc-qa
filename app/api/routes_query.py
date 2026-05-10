from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.schemas import DocumentSummary, QueryRequest, QueryResponse
from app.core.services import ApiServices, get_api_services

router = APIRouter(tags=['query'])


@router.post('/query', response_model=QueryResponse)
def query(payload: QueryRequest, services: ApiServices = Depends(get_api_services)) -> QueryResponse:
    candidates, diagnostics = services.retriever.retrieve(
        question=payload.question,
        filters=payload.filters,
        top_k=payload.top_k,
    )
    retrieval = diagnostics if payload.debug else {'candidate_count': len(candidates)}
    return services.answerer.answer(payload.question, candidates, retrieval=retrieval)


@router.get('/documents', response_model=list[DocumentSummary])
def list_documents(services: ApiServices = Depends(get_api_services)) -> list[DocumentSummary]:
    return [DocumentSummary(**doc) for doc in services.ingestion_api.list_documents()]
