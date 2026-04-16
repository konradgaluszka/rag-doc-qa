from __future__ import annotations

from collections.abc import Sequence

from sentence_transformers import CrossEncoder

from app.core.config import Settings


class Reranker:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._model: CrossEncoder | None = None

    @property
    def model(self) -> CrossEncoder:
        if self._model is None:
            self._model = CrossEncoder(self.settings.reranker_model)
        return self._model

    def rerank(self, query: str, candidates: Sequence[dict]) -> list[dict]:
        if not candidates:
            return []
        pairs = [(query, candidate['payload']['text']) for candidate in candidates]
        scores = self.model.predict(pairs)
        reranked = []
        for candidate, score in zip(candidates, scores, strict=True):
            item = dict(candidate)
            item['rerank_score'] = float(score)
            reranked.append(item)
        return sorted(reranked, key=lambda x: x['rerank_score'], reverse=True)


class SimpleLengthReranker:
    def rerank(self, query: str, candidates: Sequence[dict]) -> list[dict]:
        q_tokens = set(query.lower().split())
        scored = []
        for candidate in candidates:
            text = candidate['payload']['text'].lower()
            overlap = sum(1 for token in q_tokens if token in text)
            item = dict(candidate)
            item['rerank_score'] = float(overlap)
            scored.append(item)
        return sorted(scored, key=lambda x: (x['rerank_score'], x['score']), reverse=True)
