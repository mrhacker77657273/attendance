import csv
import io
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

try:
    from backend.models.schemas import ReportSummary, DailyReportRow
    from backend.services import attendance_service, student_service
    from backend.utils.security import get_current_admin
except ModuleNotFoundError:
    from models.schemas import ReportSummary, DailyReportRow
    from services import attendance_service, student_service
    from utils.security import get_current_admin

router = APIRouter(prefix="/reports", tags=["Reports"], dependencies=[Depends(get_current_admin)])


@router.get("/daily", response_model=ReportSummary)
def daily_report(date: Optional[str] = None, student_class: Optional[str] = None):
    date = date or datetime.now().strftime("%Y-%m-%d")
    students = student_service.get_all_students(class_filter=student_class)
    records = {r["student_id"]: r for r in attendance_service.get_attendance(date=date)}

    rows, present, late = [], 0, 0
    for s in students:
        rec = records.get(s["id"])
        status = rec["status"] if rec else "absent"
        if status == "present":
            present += 1
        elif status == "late":
            late += 1
        rows.append(DailyReportRow(
            student_id=s["id"], name=s["name"], roll_number=s["roll_number"],
            status=status, time=rec["time"] if rec else None,
        ))

    return ReportSummary(
        date=date, total_students=len(students), present=present,
        absent=len(students) - present - late, late=late, rows=rows,
    )


@router.get("/monthly")
def monthly_report(year: int, month: int, student_class: Optional[str] = None):
    start = f"{year:04d}-{month:02d}-01"
    end_day = 31
    end = f"{year:04d}-{month:02d}-{end_day:02d}"
    records = attendance_service.get_attendance_between(start, end)
    students = {s["id"]: s for s in student_service.get_all_students(class_filter=student_class)}

    summary = {}
    for r in records:
        if r["student_id"] not in students:
            continue
        summary.setdefault(r["student_id"], {"present": 0, "late": 0})
        if r["status"] == "present":
            summary[r["student_id"]]["present"] += 1
        elif r["status"] == "late":
            summary[r["student_id"]]["late"] += 1

    return [
        {
            "student_id": sid,
            "name": students[sid]["name"],
            "roll_number": students[sid]["roll_number"],
            "present_days": counts["present"],
            "late_days": counts["late"],
        }
        for sid, counts in summary.items()
    ]


@router.get("/export/csv")
def export_csv(date: Optional[str] = None, student_class: Optional[str] = None):
    report = daily_report(date=date, student_class=student_class)

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Roll Number", "Name", "Status", "Time"])
    for row in report.rows:
        writer.writerow([row.roll_number, row.name, row.status, row.time or "-"])
    buffer.seek(0)

    filename = f"attendance_{report.date}.csv"
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
