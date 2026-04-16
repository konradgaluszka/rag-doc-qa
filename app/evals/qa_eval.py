from __future__ import annotations

from app.core.services import build_services


def run_qa_eval(questions: list[str]) -> list[dict]:
    services = build_services()
    outputs = []
    for question in questions:
        candidates, diagnostics = services.retriever.retrieve(question)
        response = services.answerer.answer(question, candidates, retrieval=diagnostics)
        outputs.append({
            'question': question,
            'answer': response.answer,
            'citation_count': len(response.citations),
        })
    return outputs
