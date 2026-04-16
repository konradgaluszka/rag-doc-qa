from app.api.schemas import MetadataFilters
from app.retrieval.filters import FilterBuilder


def test_filter_builder_returns_none_for_empty_filters() -> None:
    assert FilterBuilder.build(None) is None


def test_filter_builder_builds_filetype_filter() -> None:
    result = FilterBuilder.build(MetadataFilters(file_types=['md']))
    assert result is not None
    assert result.must
