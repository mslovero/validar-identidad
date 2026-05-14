import cv2
import numpy as np

_cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
_face_cascade = cv2.CascadeClassifier(_cascade_path)


def _detect_faces(image_path: str) -> list[tuple[int, int, int, int]]:
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"No se pudo cargar: {image_path}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = _face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
    return list(faces)


def _extract_face(image_path: str) -> np.ndarray:
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"No se pudo cargar: {image_path}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = _face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
    if len(faces) == 0:
        raise ValueError(f"No se detectó rostro en: {image_path}")
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    face_roi = gray[y : y + h, x : x + w]
    return cv2.resize(face_roi, (150, 150))


def compare_faces(
    document_image_path: str,
    selfie_image_path: str,
    tolerance: float = 0.5,
) -> tuple[bool, float]:
    face_doc = _extract_face(document_image_path)
    face_selfie = _extract_face(selfie_image_path)

    hist_doc = cv2.calcHist([face_doc], [0], None, [256], [0, 256])
    hist_selfie = cv2.calcHist([face_selfie], [0], None, [256], [0, 256])
    cv2.normalize(hist_doc, hist_doc)
    cv2.normalize(hist_selfie, hist_selfie)

    correlation = cv2.compareHist(hist_doc, hist_selfie, cv2.HISTCMP_CORREL)
    score = max(0.0, correlation)
    match = score >= tolerance

    return match, round(score, 4)


def detect_face_count(image_path: str) -> int:
    try:
        return len(_detect_faces(image_path))
    except Exception:
        return 0
