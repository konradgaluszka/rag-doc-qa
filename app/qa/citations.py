from __future__ import annotations

from app.api.schemas import Citation


def build_citations(candidates: list[dict]) -> list[Citation]:
    citations: list[Citation] = []
    for candidate in candidates:
        payload = candidate['payload']
        citations.append(
            Citation(
                document_id=payload['document_id'],
                source_path=payload['source_path'],
                title=payload.get('title'),
                page_number=payload.get('page_number'),
                section_path=payload.get('section_path'),
                chunk_id=payload['chunk_id'],
                excerpt=payload['text'][:240].strip(),
            )
        )
    return citations


def citation_label(citation: Citation) -> str:
    location = f" p.{citation.page_number}" if citation.page_number else ''
    section = f" §{citation.section_path}" if citation.section_path else ''
    return f"[doc:{citation.title or citation.document_id}{location}{section} chunk:{citation.chunk_id}]"
