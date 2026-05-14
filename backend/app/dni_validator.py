import re


def validate_dni_format(dni: str) -> bool:
    """Valida formato de DNI argentino: 7 u 8 dígitos numéricos."""
    cleaned = re.sub(r"[.\-\s]", "", dni)
    return bool(re.match(r"^\d{7,8}$", cleaned))


def clean_dni(dni: str) -> str:
    return re.sub(r"[.\-\s]", "", dni)


def validate_dni_range(dni: str) -> bool:
    """Verifica que el número esté en un rango plausible."""
    cleaned = clean_dni(dni)
    if not cleaned.isdigit():
        return False
    number = int(cleaned)
    return 1_000_000 <= number <= 99_999_999


def validate_birth_date(date_str: str) -> bool:
    """Valida formato de fecha DD/MM/AAAA."""
    patterns = [
        r"\d{2}/\d{2}/\d{4}",
        r"\d{2}-\d{2}-\d{4}",
        r"\d{2}\.\d{2}\.\d{4}",
    ]
    return any(re.match(p, date_str.strip()) for p in patterns)


def validate_gender(gender: str) -> bool:
    valid = {"M", "F", "X", "MASCULINO", "FEMENINO"}
    return gender.strip().upper() in valid


def compute_dni_score(dni: str, birth_date: str | None, gender: str | None) -> float:
    score = 0.0
    total_checks = 3

    if validate_dni_format(dni) and validate_dni_range(dni):
        score += 1.0

    if birth_date and validate_birth_date(birth_date):
        score += 1.0
    else:
        total_checks -= 0 if birth_date else 1

    if gender and validate_gender(gender):
        score += 1.0
    else:
        total_checks -= 0 if gender else 1

    return score / max(total_checks, 1)
