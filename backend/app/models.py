from dataclasses import dataclass
from enum import Enum


class ValidationStatus(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    REVIEW = "manual_review"


@dataclass
class DocumentData:
    full_name: str | None = None
    dni_number: str | None = None
    birth_date: str | None = None
    gender: str | None = None
    nationality: str | None = None
    raw_text: str = ""


@dataclass
class ValidationResult:
    status: ValidationStatus
    overall_score: float
    ocr_score: float
    face_score: float
    dni_valid: bool
    details: dict | None = None
