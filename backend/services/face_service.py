"""
Core face-recognition logic built on the `face_recognition` library (dlib).

Swap-out note: if you don't want to compile dlib, replace the two functions
below (get_face_encoding / find_best_match) with a `deepface` implementation
using DeepFace.represent(...) for encoding and cosine distance for matching.
The rest of the app only calls these two functions, so nothing else changes.
"""
from typing import List, Optional, Tuple
import numpy as np
import face_recognition

# Lower = stricter match. 0.6 is the face_recognition library default.
MATCH_TOLERANCE = 0.5


def get_face_encoding(image_rgb: np.ndarray) -> Optional[np.ndarray]:
    """Detect the largest face in an RGB image and return its 128-d encoding.
    Returns None if no face is found."""
    face_locations = face_recognition.face_locations(image_rgb, model="hog")
    if not face_locations:
        return None

    # If multiple faces are in frame, use the largest (closest) one
    if len(face_locations) > 1:
        face_locations = [max(
            face_locations,
            key=lambda loc: (loc[2] - loc[0]) * (loc[1] - loc[3])  # area = height * width
        )]

    encodings = face_recognition.face_encodings(image_rgb, known_face_locations=face_locations)
    return encodings[0] if encodings else None


def find_best_match(
    unknown_encoding: np.ndarray,
    known_encodings: List[np.ndarray],
    known_ids: List[str],
    tolerance: float = MATCH_TOLERANCE,
) -> Tuple[Optional[str], Optional[float]]:
    """Compare an unknown encoding against a list of known encodings.
    Returns (student_id, confidence 0-1) for the best match, or (None, None)."""
    if not known_encodings:
        return None, None

    distances = face_recognition.face_distance(known_encodings, unknown_encoding)
    best_idx = int(np.argmin(distances))
    best_distance = float(distances[best_idx])

    if best_distance <= tolerance:
        confidence = max(0.0, 1.0 - best_distance)  # rough 0-1 confidence score
        return known_ids[best_idx], round(confidence, 4)

    return None, None


def count_faces(image_rgb: np.ndarray) -> int:
    return len(face_recognition.face_locations(image_rgb, model="hog"))
