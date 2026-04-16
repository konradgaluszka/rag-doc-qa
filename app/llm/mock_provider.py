from __future__ import annotations

from app.llm.base import BaseLLMProvider


class MockLLMProvider(BaseLLMProvider):
    def answer(self, question: str, contexts: list[dict]) -> str:
        del question
        if not contexts:
            return 'I could not answer from the retrieved documents.'
        lead = contexts[0]['payload']['text'].strip().replace('\n', ' ')
        return lead[:600]
