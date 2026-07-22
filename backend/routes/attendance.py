from typing import Optional
from fastapi import APIRouter, HTTPException, Depends

try:
    from backend.models.schemas import AttendanceMark, AttendanceOut
    from backend.services import attendance_service, student_service
    from backend.utils.security import get_current_admin
except ModuleNotFoundError:
    from models.schemas import AttendanceMark, AttendanceOut
    from services import attendance_service, student_service
    from utils.security import get_current_admin

router = APIRouter(prefix="/attendance", tags=["Attendance"], dependencies=[Depends(get_current_admin)])


@router.post("/mark", response_model=AttendanceOut)
def mark_attendance(payload: AttendanceMark):
    student = student_service.get_student_by_id(payload.student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    result = attendance_service.mark_attendance(
        student_id=payload.student_id, status=payload.status, method=payload.method
    )
    if result["already_marked"]:
        raise HTTPException(status_code=409, detail=f"{student['name']} is already marked present today")

    record = result["record"]
    return _to_out(record, student)


@router.get("", response_model=list[AttendanceOut])
def list_attendance(date: Optional[str] = None, student_id: Optional[str] = None):
    records = attendance_service.get_attendance(date=date, student_id=student_id)
    out = []
    for r in records:
        student = student_service.get_student_by_id(r["student_id"])
        out.append(_to_out(r, student))
    return out


def _to_out(record: dict, student: Optional[dict]) -> AttendanceOut:
    return AttendanceOut(
        id=record["id"],
        student_id=record["student_id"],
        student_name=student["name"] if student else None,
        roll_number=student["roll_number"] if student else None,
        date=record["date"],
        time=record["time"],
        status=record["status"],
        method=record["method"],
        confidence=record.get("confidence"),
    )
