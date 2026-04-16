from __future__ import annotations

from app.core.config import Settings
from app.ingestion.metadata import Chunk, DocumentElement, DocumentMetadata


class Chunker:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def chunk_document(self, metadata: DocumentMetadata, elements: list[DocumentElement]) -> list[Chunk]:
        chunks: list[Chunk] = []
        buffer = ''
        section_path: str | None = None
        page_number: int | None = None
        chunk_index = 0

        def flush() -> None:
            nonlocal buffer, chunk_index, section_path, page_number
            text = buffer.strip()
            if len(text) >= self.settings.min_chunk_size or (text and not chunks):
                chunks.append(
                    Chunk(
                        chunk_id=f'{metadata.document_id}-{chunk_index}',
                        document_id=metadata.document_id,
                        source_path=metadata.source_path,
                        file_type=metadata.file_type,
                        title=metadata.title,
                        text=text,
                        chunk_index=chunk_index,
                        page_number=page_number,
                        section_path=section_path,
                        tags=metadata.tags,
                    )
                )
                chunk_index += 1
            if self.settings.chunk_overlap_chars > 0 and text:
                buffer = text[-self.settings.chunk_overlap_chars :]
            else:
                buffer = ''

        for element in elements:
            element_text = element.text.strip()
            if not element_text:
                continue
            candidate = f'{buffer}\n\n{element_text}'.strip() if buffer else element_text
            if len(candidate) > self.settings.chunk_size_chars and buffer:
                flush()
            buffer = f'{buffer}\n\n{element_text}'.strip() if buffer else element_text
            section_path = element.section_path or section_path
            page_number = element.page_number or page_number
            while len(buffer) > self.settings.chunk_size_chars:
                head = buffer[: self.settings.chunk_size_chars]
                last_break = max(head.rfind('\n\n'), head.rfind('. '), head.rfind(' '))
                split_at = last_break if last_break > self.settings.min_chunk_size else self.settings.chunk_size_chars
                part = buffer[:split_at].strip()
                if part:
                    chunks.append(
                        Chunk(
                            chunk_id=f'{metadata.document_id}-{chunk_index}',
                            document_id=metadata.document_id,
                            source_path=metadata.source_path,
                            file_type=metadata.file_type,
                            title=metadata.title,
                            text=part,
                            chunk_index=chunk_index,
                            page_number=page_number,
                            section_path=section_path,
                            tags=metadata.tags,
                        )
                    )
                    chunk_index += 1
                buffer = buffer[max(0, split_at - self.settings.chunk_overlap_chars):].strip()

        if buffer.strip():
            flush()
        return chunks
