from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader

from app.ingestion.metadata import DocumentElement


def parse_pdf(path: Path) -> list[DocumentElement]:
    reader = PdfReader(str(path))
    elements: list[DocumentElement] = []
    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or '').strip()
        if text:
            elements.append(DocumentElement(text=text, page_number=index, section_path=f'Page {index}'))
    return elements
