"""In-memory persistence layer for the face attendance app.

This replaces cloud storage and disk-backed persistence with an in-process
memory store so all data stays on the local device while the app is running.
"""
import os
from typing import Any, Dict, List, Optional

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency in minimal environments
    def load_dotenv() -> None:
        return None

load_dotenv()


class LocalDocumentSnapshot:
    def __init__(self, data: dict, exists: bool = True):
        self._data = data
        self._exists = exists

    def to_dict(self) -> dict:
        return self._data

    @property
    def exists(self) -> bool:
        return self._exists


class LocalQuery:
    def __init__(self, collection: "LocalCollection", conditions: Optional[List[tuple]] = None, limit_value: Optional[int] = None):
        self.collection = collection
        self.conditions = conditions or []
        self.limit_value = limit_value

    def where(self, field: str, operator: str, value: Any) -> "LocalQuery":
        self.conditions.append((field, operator, value))
        return self

    def limit(self, limit: int) -> "LocalQuery":
        self.limit_value = limit
        return self

    def stream(self) -> List[LocalDocumentSnapshot]:
        return self.collection._stream(self.conditions, self.limit_value)


class LocalDocument:
    def __init__(self, collection: "LocalCollection", doc_id: str):
        self.collection = collection
        self.doc_id = doc_id

    def set(self, payload: dict) -> None:
        self.collection.db._write_document(self.collection.name, self.doc_id, payload)

    def get(self) -> LocalDocumentSnapshot:
        data = self.collection.db._read_document(self.collection.name, self.doc_id)
        return LocalDocumentSnapshot(data, exists=data is not None)

    def delete(self) -> None:
        self.collection.db._delete_document(self.collection.name, self.doc_id)


class LocalCollection:
    def __init__(self, db: "LocalDB", name: str):
        self.db = db
        self.name = name

    def document(self, doc_id: str) -> LocalDocument:
        return LocalDocument(self, doc_id)

    def where(self, field: str, operator: str, value: Any) -> LocalQuery:
        return LocalQuery(self, [(field, operator, value)])

    def _stream(self, conditions: List[tuple], limit_value: Optional[int]) -> List[LocalDocumentSnapshot]:
        docs = self.db._read_collection(self.name)
        filtered = []
        for doc in docs:
            if self.db._matches(doc, conditions):
                filtered.append(LocalDocumentSnapshot(doc))
        if limit_value is not None:
            filtered = filtered[:limit_value]
        return filtered


class LocalBucketBlob:
    def __init__(self, bucket: "LocalBucket", blob_name: str):
        self.bucket = bucket
        self.blob_name = blob_name
        self.public_url = ""

    def upload_from_string(self, data: bytes, content_type: str = "application/octet-stream") -> None:
        self.bucket.blobs[self.blob_name] = data
        self.public_url = f"/photos/{self.blob_name}"

    def make_public(self) -> None:
        return None

    def delete(self) -> None:
        self.bucket.blobs.pop(self.blob_name, None)


class LocalBucket:
    def __init__(self):
        self.blobs: Dict[str, bytes] = {}

    def blob(self, blob_name: str) -> LocalBucketBlob:
        return LocalBucketBlob(self, blob_name)


class LocalDB:
    def __init__(self):
        self._collections: Dict[str, Dict[str, dict]] = {}

    def collection(self, collection_name: str) -> LocalCollection:
        self._collections.setdefault(collection_name, {})
        return LocalCollection(self, collection_name)

    def clear_collection(self, collection_name: str) -> None:
        self._collections[collection_name] = {}

    def _read_collection(self, collection_name: str) -> List[dict]:
        return list(self._collections.setdefault(collection_name, {}).values())

    def _read_document(self, collection_name: str, doc_id: str) -> Optional[dict]:
        docs = self._collections.setdefault(collection_name, {})
        return docs.get(doc_id)

    def _write_document(self, collection_name: str, doc_id: str, payload: dict) -> None:
        docs = self._collections.setdefault(collection_name, {})
        docs[doc_id] = dict(payload)

    def _delete_document(self, collection_name: str, doc_id: str) -> None:
        docs = self._collections.setdefault(collection_name, {})
        docs.pop(doc_id, None)

    def _matches(self, doc: dict, conditions: List[tuple]) -> bool:
        for field, operator, expected in conditions:
            actual = doc.get(field)
            if operator == "==":
                if actual != expected:
                    return False
            elif operator == ">=":
                if actual is None or actual < expected:
                    return False
            elif operator == "<=":
                if actual is None or actual > expected:
                    return False
            else:
                raise NotImplementedError(f"Unsupported operator: {operator}")
        return True


_db = None
_bucket = None


def get_db() -> LocalDB:
    global _db
    if _db is None:
        _db = LocalDB()
    return _db


def get_bucket() -> LocalBucket:
    global _bucket
    if _bucket is None:
        _bucket = LocalBucket()
    return _bucket


# Collection names (single source of truth)
STUDENTS_COLLECTION = "students"
ATTENDANCE_COLLECTION = "attendance"
ADMINS_COLLECTION = "admins"
