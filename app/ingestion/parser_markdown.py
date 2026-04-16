from __future__ import annotations

from pathlib import Path

from app.ingestion.metadata import DocumentElement


def parse_markdown(path: Path) -> list[DocumentElement]:
    text = path.read_text(encoding='utf-8')
    elements: list[DocumentElement] = []
    current_section: list[str] = []
    buffer: list[str] = []

    def flush() -> None:
        if buffer:
            elements.append(
                DocumentElement(
                    text="\n".join(buffer).strip(),
                    section_path=" > ".join(current_section) if current_section else None,
                )
            )
            buffer.clear()

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith('#'):
            flush()
            level = len(line) - len(line.lstrip('#'))
            heading = line.lstrip('#').strip()
            current_section[:] = current_section[: max(0, level - 1)]
            current_section.append(heading)
            continue
        buffer.append(line)

    flush()
    return [element for element in elements if element.text]
