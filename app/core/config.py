from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = Field(default='rag-doc-qa', alias='APP_NAME')
    app_host: str = Field(default='0.0.0.0', alias='APP_HOST')
    app_port: int = Field(default=8000, alias='APP_PORT')
    log_level: str = Field(default='INFO', alias='LOG_LEVEL')

    qdrant_url: str = Field(default='http://localhost:6333', alias='QDRANT_URL')
    qdrant_collection: str = Field(default='documents', alias='QDRANT_COLLECTION')

    embedding_model: str = Field(default='sentence-transformers/all-MiniLM-L6-v2', alias='EMBEDDING_MODEL')
    reranker_model: str = Field(default='cross-encoder/ms-marco-MiniLM-L-6-v2', alias='RERANKER_MODEL')

    llm_provider: str = Field(default='mock', alias='LLM_PROVIDER')
    openai_api_key: str | None = Field(default=None, alias='OPENAI_API_KEY')
    openai_model: str = Field(default='gpt-4.1-mini', alias='OPENAI_MODEL')

    chunk_size_chars: int = Field(default=1200, alias='CHUNK_SIZE_CHARS')
    chunk_overlap_chars: int = Field(default=150, alias='CHUNK_OVERLAP_CHARS')
    min_chunk_size: int = Field(default=250, alias='MIN_CHUNK_SIZE')

    retrieval_top_n: int = Field(default=20, alias='RETRIEVAL_TOP_N')
    rerank_top_k: int = Field(default=6, alias='RERANK_TOP_K')
    min_vector_score: float = Field(default=0.2, alias='MIN_VECTOR_SCORE')
    strict_grounded_answering: bool = Field(default=True, alias='STRICT_GROUNDED_ANSWERING')

    data_dir: Path = Field(default=Path('./data/sample_docs'), alias='DATA_DIR')
    upload_dir: Path = Field(default=Path('./data/uploads'), alias='UPLOAD_DIR')
    object_store_dir: Path = Field(default=Path('./data/objects'), alias='OBJECT_STORE_DIR')
    metadata_db_path: Path = Field(default=Path('./data/metadata.db'), alias='METADATA_DB_PATH')
    worker_poll_interval_seconds: float = Field(default=2.0, alias='WORKER_POLL_INTERVAL_SECONDS')


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.object_store_dir.mkdir(parents=True, exist_ok=True)
    settings.metadata_db_path.parent.mkdir(parents=True, exist_ok=True)
    return settings
