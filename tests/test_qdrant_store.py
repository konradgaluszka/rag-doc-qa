from uuid import UUID

from app.retrieval.ids import qdrant_point_id


def test_point_id_is_deterministic_uuid() -> None:
    point_id = qdrant_point_id('reporting-0')

    assert point_id == qdrant_point_id('reporting-0')
    assert UUID(point_id).version == 5
