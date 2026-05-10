from __future__ import annotations

import hashlib
import mimetypes
from pathlib import Path
from shutil import copy2
from uuid import uuid4

from app.persistence.metadata_store import StoredObject


class LocalObjectStore:
    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def save_bytes(self, filename: str, data: bytes, content_type: str | None = None) -> StoredObject:
        object_id = str(uuid4())
        stored_path = self.root_dir / object_id / filename
        stored_path.parent.mkdir(parents=True, exist_ok=True)
        stored_path.write_bytes(data)
        return StoredObject(
            object_id=object_id,
            original_filename=filename,
            stored_path=str(stored_path),
            content_type=content_type,
            size_bytes=len(data),
            checksum=self._checksum(data),
        )

    def copy_from_path(self, path: Path) -> StoredObject:
        object_id = str(uuid4())
        stored_path = self.root_dir / object_id / path.name
        stored_path.parent.mkdir(parents=True, exist_ok=True)
        copy2(path, stored_path)
        data = stored_path.read_bytes()
        content_type, _ = mimetypes.guess_type(path.name)
        return StoredObject(
            object_id=object_id,
            original_filename=path.name,
            stored_path=str(stored_path),
            content_type=content_type,
            size_bytes=stored_path.stat().st_size,
            checksum=self._checksum(data),
        )

    @staticmethod
    def _checksum(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()
