import uuid
from datetime import datetime
from typing import List, Optional

try:
    from backend.config.local_storage import get_db, ATTENDANCE_COLLECTION
except ModuleNotFoundError:
    from config.local_storage import get_db, ATTENDANCE_COLLECTION


def already_marked_today(student_id: str, date_str: str) -> bool:
    db = get_db()
    query = (
        db.collection(ATTENDANCE_COLLECTION)
        .where("student_id", "==", student_id)
        .where("date", "==", date_str)
        .limit(1)
    )
    return len(list(query.stream())) > 0


def mark_attendance(student_id: str, status: str = "present",
                     method: str = "manual", confidence: Optional[float] = None) -> dict:
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")

    if already_marked_today(student_id, date_str):
        return {"already_marked": True}

    db = get_db()
    record_id = str(uuid.uuid4())
    record = {
        "id": record_id,
        "student_id": student_id,
        "date": date_str,
        "time": now.strftime("%H:%M:%S"),
        "status": status,
        "method": method,
        "confidence": confidence,
        "created_at": now.isoformat(),
    }
    db.collection(ATTENDANCE_COLLECTION).document(record_id).set(record)
    return {"already_marked": False, "record": record}


def get_attendance(date: Optional[str] = None, student_id: Optional[str] = None) -> List[dict]:
    db = get_db()
    query = db.collection(ATTENDANCE_COLLECTION)
    if date:
        query = query.where("date", "==", date)
    if student_id:
        query = query.where("student_id", "==", student_id)
    records = [doc.to_dict() for doc in query.stream()]
    records.sort(key=lambda r: (r.get("date", ""), r.get("time", "")), reverse=True)
    return records


def get_attendance_between(start_date: str, end_date: str, student_id: Optional[str] = None) -> List[dict]:
    db = get_db()
    query = (
        db.collection(ATTENDANCE_COLLECTION)
        .where("date", ">=", start_date)
        .where("date", "<=", end_date)
    )
    if student_id:
        query = query.where("student_id", "==", student_id)
    return [doc.to_dict() for doc in query.stream()]
