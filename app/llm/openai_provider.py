from __future__ import annotations

from openai import OpenAI

from app.core.config import Settings
from app.llm.base import BaseLLMProvider


class OpenAIProvider(BaseLLMProvider):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = OpenAI(api_key=settings.openai_api_key)

    def answer(self, question: str, contexts: list[dict]) -> str:
        evidence = '\n\n'.join(
            f"Source {idx + 1}: {context['payload']['text']}" for idx, context in enumerate(contexts)
        )
        prompt = (
            'Answer the question using only the evidence below. '
            'If the answer is not fully supported, say that the evidence is insufficient.\n\n'
            f'Question: {question}\n\nEvidence:\n{evidence}'
        )
        response = self.client.responses.create(
            model=self.settings.openai_model,
            input=prompt,
            temperature=0,
        )
        return response.output_text.strip()
