from __future__ import annotations

from uuid import NAMESPACE_URL, uuid5


def qdrant_point_id(chunk_id: str) -> str:
    return str(uuid5(NAMESPACE_URL, chunk_id))
