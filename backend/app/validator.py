from .dni_validator import compute_dni_score
from .face_comparator import compare_faces, detect_face_count
from .models import DocumentData, ValidationResult, ValidationStatus
from .ocr_extractor import extract_document_data

THRESHOLD_APPROVED = 0.75
THRESHOLD_REVIEW = 0.50


def validate_identity(
    document_image_path: str,
    selfie_image_path: str,
) -> ValidationResult:
    doc_data: DocumentData = extract_document_data(document_image_path)

    details = {"raw_text": doc_data.raw_text, "extracted": {}}

    if doc_data.dni_number:
        details["extracted"]["dni"] = doc_data.dni_number
    if doc_data.full_name:
        details["extracted"]["nombre"] = doc_data.full_name
    if doc_data.birth_date:
        details["extracted"]["nacimiento"] = doc_data.birth_date
    if doc_data.gender:
        details["extracted"]["sexo"] = doc_data.gender

    ocr_score = 0.0
    dni_valid = False
    if doc_data.dni_number:
        ocr_score = compute_dni_score(
            doc_data.dni_number, doc_data.birth_date, doc_data.gender
        )
        from .dni_validator import validate_dni_format, validate_dni_range

        dni_valid = validate_dni_format(doc_data.dni_number) and validate_dni_range(
            doc_data.dni_number
        )
    else:
        details["ocr_error"] = "No se pudo extraer número de DNI"

    selfie_faces = detect_face_count(selfie_image_path)
    if selfie_faces != 1:
        details["face_warning"] = (
            f"Se detectaron {selfie_faces} rostros en la selfie (se espera 1)"
        )

    face_match, face_score = compare_faces(document_image_path, selfie_image_path)
    details["face_match"] = face_match
    details["face_distance_score"] = face_score

    overall_score = (ocr_score * 0.4) + (face_score * 0.6)

    if overall_score >= THRESHOLD_APPROVED and dni_valid and face_match:
        status = ValidationStatus.APPROVED
    elif overall_score >= THRESHOLD_REVIEW:
        status = ValidationStatus.REVIEW
    else:
        status = ValidationStatus.REJECTED

    return ValidationResult(
        status=status,
        overall_score=round(overall_score, 4),
        ocr_score=round(ocr_score, 4),
        face_score=round(face_score, 4),
        dni_valid=dni_valid,
        details=details,
    )
