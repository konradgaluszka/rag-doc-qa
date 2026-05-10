from __future__ import annotations

from pathlib import Path

from app.core.exceptions import IngestionError
from app.ingestion.chunker import Chunker
from app.ingestion.metadata import Chunk, build_document_metadata
from app.ingestion.parser_markdown import parse_markdown
from app.ingestion.parser_pdf import parse_pdf

SUPPORTED_EXTENSIONS = {'.pdf', '.md', '.markdown'}


class Loader:
    def __init__(self, chunker: Chunker) -> None:
        self.chunker = chunker

    def load_file(
        self,
        path: Path,
        *,
        document_id: str | None = None,
        source_path: str | None = None,
        title: str | None = None,
        tags: list[str] | None = None,
    ) -> tuple[dict, list[Chunk]]:
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise IngestionError(f'Unsupported file type: {path.suffix}')
        metadata = build_document_metadata(path)
        if document_id is not None:
            metadata.document_id = document_id
        if source_path is not None:
            metadata.source_path = source_path
        if title is not None:
            metadata.title = title
        if tags is not None:
            metadata.tags = tags
        if path.suffix.lower() in {'.md', '.markdown'}:
            elements = parse_markdown(path)
        else:
            elements = parse_pdf(path)
        chunks = self.chunker.chunk_document(metadata, elements)
        return {
            'document_id': metadata.document_id,
            'title': metadata.title,
            'source_path': metadata.source_path,
            'file_type': metadata.file_type,
            'chunk_count': len(chunks),
        }, chunks

    def load_folder(self, folder: Path, recursive: bool = True) -> tuple[list[dict], list[Chunk]]:
        docs: list[dict] = []
        all_chunks: list[Chunk] = []
        iterator = folder.rglob('*') if recursive else folder.glob('*')
        for path in iterator:
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
                summary, chunks = self.load_file(path)
                docs.append(summary)
                all_chunks.extend(chunks)
        return docs, all_chunks
