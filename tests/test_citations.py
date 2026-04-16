from app.qa.citations import build_citations, citation_label


def test_citations_build_and_label() -> None:
    citations = build_citations([
        {'payload': {'document_id': 'doc', 'source_path': 'a.md', 'title': 'A', 'chunk_id': 'doc-1', 'text': 'hello', 'page_number': 2, 'section_path': 'Intro'}}
    ])
    assert citations[0].document_id == 'doc'
    assert 'chunk:doc-1' in citation_label(citations[0])
