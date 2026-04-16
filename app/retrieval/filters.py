from __future__ import annotations

try:
    from qdrant_client.http import models
except ModuleNotFoundError:  # pragma: no cover
    class _DummyMatchAny:
        def __init__(self, any: list[str]) -> None:
            self.any = any

    class _DummyMatchText:
        def __init__(self, text: str) -> None:
            self.text = text

    class _DummyRange:
        def __init__(self, gte=None, lte=None) -> None:
            self.gte = gte
            self.lte = lte

    class _DummyFieldCondition:
        def __init__(self, key: str, match=None, range=None) -> None:
            self.key = key
            self.match = match
            self.range = range

    class _DummyFilter:
        def __init__(self, must: list) -> None:
            self.must = must

    class models:  # type: ignore
        MatchAny = _DummyMatchAny
        MatchText = _DummyMatchText
        Range = _DummyRange
        FieldCondition = _DummyFieldCondition
        Filter = _DummyFilter

from app.api.schemas import MetadataFilters


class FilterBuilder:
    @staticmethod
    def build(filters: MetadataFilters | None) -> models.Filter | None:
        if filters is None:
            return None
        conditions: list[models.FieldCondition] = []
        if filters.file_types:
            conditions.append(models.FieldCondition(key='file_type', match=models.MatchAny(any=filters.file_types)))
        if filters.document_ids:
            conditions.append(models.FieldCondition(key='document_id', match=models.MatchAny(any=filters.document_ids)))
        if filters.tags:
            conditions.append(models.FieldCondition(key='tags', match=models.MatchAny(any=filters.tags)))
        if filters.title_contains:
            conditions.append(models.FieldCondition(key='title', match=models.MatchText(text=filters.title_contains)))
        if filters.section_prefix:
            conditions.append(models.FieldCondition(key='section_path', match=models.MatchText(text=filters.section_prefix)))
        if filters.page_from is not None or filters.page_to is not None:
            conditions.append(
                models.FieldCondition(
                    key='page_number',
                    range=models.Range(gte=filters.page_from, lte=filters.page_to),
                )
            )
        if not conditions:
            return None
        return models.Filter(must=conditions)
