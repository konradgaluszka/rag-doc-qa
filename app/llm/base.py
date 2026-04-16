from __future__ import annotations

from abc import ABC, abstractmethod


class BaseLLMProvider(ABC):
    @abstractmethod
    def answer(self, question: str, contexts: list[dict]) -> str:
        raise NotImplementedError
