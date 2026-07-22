import uuid
from datetime import datetime
from typing import List, Optional

try:
    from backend.config.local_storage import get_db, get_bucket, STUDENTS_COLLECTION
    from backend.utils.embeddings import encoding_to_list, image_bytes_from_base64
except ModuleNotFoundError:
    from config.local_storage import get_db, get_bucket, STUDENTS_COLLECTION
    from utils.embeddings import encoding_to_list, image_bytes_from_base64


def create_student(name: str, roll_number: str, student_class: str,
                    email: Optional[str], encoding, image_base64: str) -> dict:
    db = get_db()
    student_id = str(uuid.uuid4())

    photo_url = _upload_photo(student_id, image_base64)

    doc = {
        "id": student_id,
        "name": name,
        "roll_number": roll_number,
        "class": student_class,
        "email": email,
        "face_encoding": encoding_to_list(encoding),
        "photo_url": photo_url,
        "created_at": datetime.utcnow().isoformat(),
    }
    db.collection(STUDENTS_COLLECTION).document(student_id).set(doc)
    return doc


def _upload_photo(student_id: str, image_base64: str) -> Optional[str]:
    try:
        bucket = get_bucket()
        blob = bucket.blob(f"student_photos/{student_id}.jpg")
        blob.upload_from_string(image_bytes_from_base64(image_base64), content_type="image/jpeg")
        blob.make_public()
        return blob.public_url
    except Exception:
        # Storage bucket may not be configured yet - registration still succeeds
        return None


def get_all_students(class_filter: Optional[str] = None) -> List[dict]:
    db = get_db()
    query = db.collection(STUDENTS_COLLECTION)
    if class_filter:
        query = query.where("class", "==", class_filter)
    return [doc.to_dict() for doc in query.stream()]


def get_student_by_id(student_id: str) -> Optional[dict]:
    db = get_db()
    doc = db.collection(STUDENTS_COLLECTION).document(student_id).get()
    return doc.to_dict() if doc.exists else None


def delete_student(student_id: str) -> bool:
    db = get_db()
    ref = db.collection(STUDENTS_COLLECTION).document(student_id)
    if not ref.get().exists:
        return False
    ref.delete()
    try:
        get_bucket().blob(f"student_photos/{student_id}.jpg").delete()
    except Exception:
        pass
    return True


def get_all_encodings(class_filter: Optional[str] = None):
    """Returns (encodings: list[np.ndarray-ready list], ids: list[str]) for matching."""
    from utils.embeddings import list_to_encoding
    students = get_all_students(class_filter)
    encodings = [list_to_encoding(s["face_encoding"]) for s in students if s.get("face_encoding")]
    ids = [s["id"] for s in students if s.get("face_encoding")]
    return encodings, ids
