from __future__ import annotations

from app.api.schemas import QueryResponse
from app.llm.base import BaseLLMProvider
from app.qa.citations import build_citations, citation_label
from app.qa.grounding import has_sufficient_evidence


class Answerer:
    def __init__(self, llm_provider: BaseLLMProvider, strict_grounding: bool = True) -> None:
        self.llm_provider = llm_provider
        self.strict_grounding = strict_grounding

    def answer(self, question: str, candidates: list[dict], retrieval: dict | None = None) -> QueryResponse:
        citations = build_citations(candidates)
        if self.strict_grounding and not has_sufficient_evidence(candidates):
            return QueryResponse(
                answer='I could not answer from the retrieved documents. Please refine your question or relax the filters.',
                citations=citations,
                retrieval=retrieval,
            )
        raw_answer = self.llm_provider.answer(question, candidates)
        if citations:
            labels = ' '.join(citation_label(citation) for citation in citations[:3])
            raw_answer = f'{raw_answer}\n\nSources: {labels}'
        return QueryResponse(answer=raw_answer, citations=citations, retrieval=retrieval)
