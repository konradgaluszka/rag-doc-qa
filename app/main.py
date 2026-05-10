from __future__ import annotations

from fastapi import FastAPI

from app.api.routes_health import router as health_router
from app.api.routes_ingest import router as ingest_router
from app.api.routes_jobs import router as jobs_router
from app.api.routes_query import router as query_router
from app.core.services import build_api_services


app = FastAPI(title='RAG Document QA')
app.include_router(health_router)
app.include_router(ingest_router)
app.include_router(jobs_router)
app.include_router(query_router)


@app.on_event('startup')
def startup_event() -> None:
    app.state.services = build_api_services()
