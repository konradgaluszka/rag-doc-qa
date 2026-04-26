from fastapi import APIRouter, Depends, HTTPException

from app.core.services import get_services

router = APIRouter()


@router.get('/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


@router.get('/livez')
def livez() -> dict[str, str]:
    return {'status': 'ok'}


@router.get('/readyz')
def readyz(services=Depends(get_services)) -> dict[str, str]:
    if not services.store.is_ready():
        raise HTTPException(status_code=503, detail='Qdrant is not ready')
    return {'status': 'ok'}
