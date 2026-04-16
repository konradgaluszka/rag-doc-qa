from app.core.config import Settings
from app.ingestion.chunker import Chunker
from app.ingestion.metadata import DocumentElement, DocumentMetadata


def test_chunker_produces_chunks() -> None:
    settings = Settings(CHUNK_SIZE_CHARS=100, CHUNK_OVERLAP_CHARS=10, MIN_CHUNK_SIZE=20)
    chunker = Chunker(settings)
    metadata = DocumentMetadata(document_id='doc', title='Doc', source_path='doc.md', file_type='md')
    elements = [DocumentElement(text='A' * 80), DocumentElement(text='B' * 80, section_path='Section')]
    chunks = chunker.chunk_document(metadata, elements)
    assert len(chunks) >= 2
    assert chunks[0].document_id == 'doc'
