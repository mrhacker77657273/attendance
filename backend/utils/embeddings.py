import base64
import io
import re
import numpy as np
from PIL import Image


def base64_to_image(image_base64: str) -> np.ndarray:
    """Accepts a raw base64 string or a data URL (data:image/jpeg;base64,...)
    and returns an RGB numpy array suitable for face_recognition."""
    cleaned = re.sub(r"^data:image/\w+;base64,", "", image_base64)
    img_bytes = base64.b64decode(cleaned)
    image = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    return np.array(image)


def image_bytes_from_base64(image_base64: str) -> bytes:
    cleaned = re.sub(r"^data:image/\w+;base64,", "", image_base64)
    return base64.b64decode(cleaned)


def encoding_to_list(encoding: np.ndarray) -> list:
    """Store a 128-d face encoding as a plain list of floats (Firestore-friendly)."""
    return [float(x) for x in encoding]


def list_to_encoding(values: list) -> np.ndarray:
    return np.array(values, dtype=np.float64)
