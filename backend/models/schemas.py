from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ---------- Auth ----------
class AdminRegister(BaseModel):
    name: str
    email: str
    password: str


class AdminLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Students ----------
class StudentCreate(BaseModel):
    name: str
    roll_number: str
    student_class: str = Field(..., alias="class")
    email: Optional[str] = None
    image_base64: str  # data URL or raw base64 of the face photo

    class Config:
        populate_by_name = True


class StudentOut(BaseModel):
    id: str
    name: str
    roll_number: str
    student_class: str
    email: Optional[str] = None
    photo_url: Optional[str] = None
    created_at: Optional[str] = None


# ---------- Attendance ----------
class AttendanceMark(BaseModel):
    student_id: str
    status: str = "present"  # present | late | absent
    method: str = "manual"   # manual | face


class AttendanceOut(BaseModel):
    id: str
    student_id: str
    student_name: Optional[str] = None
    roll_number: Optional[str] = None
    date: str
    time: str
    status: str
    method: str
    confidence: Optional[float] = None


# ---------- Recognition ----------
class RecognitionRequest(BaseModel):
    image_base64: str
    session_class: Optional[str] = None  # optional filter e.g. only match students in this class


class RecognitionResult(BaseModel):
    matched: bool
    student: Optional[StudentOut] = None
    confidence: Optional[float] = None
    attendance_marked: bool = False
    message: str


# ---------- Reports ----------
class DailyReportRow(BaseModel):
    student_id: str
    name: str
    roll_number: str
    status: str
    time: Optional[str] = None


class ReportSummary(BaseModel):
    date: str
    total_students: int
    present: int
    absent: int
    late: int
    rows: List[DailyReportRow]
