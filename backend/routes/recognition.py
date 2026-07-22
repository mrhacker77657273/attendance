from fastapi import APIRouter, Depends

try:
    from backend.models.schemas import RecognitionRequest, RecognitionResult, StudentOut
    from backend.services import face_service, student_service, attendance_service
    from backend.utils.embeddings import base64_to_image
    from backend.utils.security import get_current_admin
except ModuleNotFoundError:
    from models.schemas import RecognitionRequest, RecognitionResult, StudentOut
    from services import face_service, student_service, attendance_service
    from utils.embeddings import base64_to_image
    from utils.security import get_current_admin

router = APIRouter(prefix="/recognition", tags=["Recognition"], dependencies=[Depends(get_current_admin)])


@router.post("/recognize", response_model=RecognitionResult)
def recognize_face(payload: RecognitionRequest):
    image = base64_to_image(payload.image_base64)

    unknown_encoding = face_service.get_face_encoding(image)
    if unknown_encoding is None:
        return RecognitionResult(matched=False, message="No face detected. Center your face in the frame.")

    known_encodings, known_ids = student_service.get_all_encodings(class_filter=payload.session_class)
    student_id, confidence = face_service.find_best_match(unknown_encoding, known_encodings, known_ids)

    if student_id is None:
        return RecognitionResult(matched=False, message="Face not recognized. This student may not be registered.")

    student_doc = student_service.get_student_by_id(student_id)
    student_out = StudentOut(
        id=student_doc["id"],
        name=student_doc["name"],
        roll_number=student_doc["roll_number"],
        student_class=student_doc.get("class", ""),
        email=student_doc.get("email"),
        photo_url=student_doc.get("photo_url"),
        created_at=student_doc.get("created_at"),
    )

    result = attendance_service.mark_attendance(student_id=student_id, status="present",
                                                  method="face", confidence=confidence)
    if result["already_marked"]:
        return RecognitionResult(
            matched=True, student=student_out, confidence=confidence,
            attendance_marked=False,
            message=f"{student_doc['name']} was already marked present today.",
        )

    return RecognitionResult(
        matched=True, student=student_out, confidence=confidence,
        attendance_marked=True,
        message=f"Welcome, {student_doc['name']}! Attendance marked.",
    )
