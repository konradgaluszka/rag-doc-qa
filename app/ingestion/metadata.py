from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass(slots=True)
class DocumentMetadata:
    document_id: str
    title: str
    source_path: str
    file_type: str
    tags: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(slots=True)
class DocumentElement:
    text: str
    page_number: int | None = None
    section_path: str | None = None


@dataclass(slots=True)
class Chunk:
    chunk_id: str
    document_id: str
    source_path: str
    file_type: str
    title: str
    text: str
    chunk_index: int
    page_number: int | None = None
    section_path: str | None = None
    tags: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def token_estimate(self) -> int:
        return max(1, len(self.text) // 4)


def build_document_metadata(path: Path) -> DocumentMetadata:
    return DocumentMetadata(
        document_id=path.stem.lower().replace(' ', '-'),
        title=path.stem,
        source_path=str(path),
        file_type=path.suffix.lstrip('.').lower(),
        tags=[path.parent.name] if path.parent.name not in ('', '.') else [],
    )
