from typing import Optional
from fastapi import APIRouter, HTTPException, Depends

try:
    from backend.models.schemas import StudentCreate, StudentOut
    from backend.services import student_service, face_service
    from backend.utils.embeddings import base64_to_image
    from backend.utils.security import get_current_admin
except ModuleNotFoundError:
    from models.schemas import StudentCreate, StudentOut
    from services import student_service, face_service
    from utils.embeddings import base64_to_image
    from utils.security import get_current_admin

router = APIRouter(prefix="/students", tags=["Students"], dependencies=[Depends(get_current_admin)])


@router.post("", response_model=StudentOut)
def register_student(payload: StudentCreate):
    image = base64_to_image(payload.image_base64)

    face_count = face_service.count_faces(image)
    if face_count == 0:
        raise HTTPException(status_code=400, detail="No face detected in the image. Please retake the photo.")
    if face_count > 1:
        raise HTTPException(status_code=400, detail="Multiple faces detected. Please use a photo with only one person.")

    encoding = face_service.get_face_encoding(image)
    if encoding is None:
        raise HTTPException(status_code=400, detail="Could not extract face features. Try a clearer, front-facing photo.")

    doc = student_service.create_student(
        name=payload.name,
        roll_number=payload.roll_number,
        student_class=payload.student_class,
        email=payload.email,
        encoding=encoding,
        image_base64=payload.image_base64,
    )
    return _to_out(doc)


@router.get("", response_model=list[StudentOut])
def list_students(student_class: Optional[str] = None):
    students = student_service.get_all_students(class_filter=student_class)
    return [_to_out(s) for s in students]


@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: str):
    student = student_service.get_student_by_id(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return _to_out(student)


@router.delete("/{student_id}")
def remove_student(student_id: str):
    ok = student_service.delete_student(student_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted successfully"}


def _to_out(doc: dict) -> StudentOut:
    return StudentOut(
        id=doc["id"],
        name=doc["name"],
        roll_number=doc["roll_number"],
        student_class=doc.get("class", ""),
        email=doc.get("email"),
        photo_url=doc.get("photo_url"),
        created_at=doc.get("created_at"),
    )
