from __future__ import annotations

from dataclasses import dataclass

from app.core.services import build_services


@dataclass
class RetrievalCase:
    question: str
    expected_document_id: str


def run_retrieval_eval(cases: list[RetrievalCase]) -> list[dict]:
    services = build_services()
    results = []
    for case in cases:
        candidates, diagnostics = services.retriever.retrieve(case.question)
        hit = candidates[0]['payload']['document_id'] if candidates else None
        results.append({
            'question': case.question,
            'expected_document_id': case.expected_document_id,
            'actual_document_id': hit,
            'passed': hit == case.expected_document_id,
            'diagnostics': diagnostics,
        })
    return results
