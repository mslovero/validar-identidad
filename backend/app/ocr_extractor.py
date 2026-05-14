import os
import re

import cv2
import numpy as np
from PIL import Image
import tesserocr

from .models import DocumentData

_TESSDATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "tessdata")


def preprocess_image(image_path: str) -> np.ndarray:
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"No se pudo cargar la imagen: {image_path}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    gray = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )
    return gray


def extract_text(image_path: str) -> str:
    processed = preprocess_image(image_path)
    pil_image = Image.fromarray(processed)
    text = tesserocr.image_to_text(pil_image, path=_TESSDATA_DIR, lang="spa+eng")
    return text


def parse_dni_front(raw_text: str) -> DocumentData:
    data = DocumentData(raw_text=raw_text)
    lines = [line.strip() for line in raw_text.split("\n") if line.strip()]

    for i, line in enumerate(lines):
        upper = line.upper()

        if "DNI" in upper and not data.dni_number:
            dni_match = re.search(r"(\d[\d.\s]{6,10}\d)", line)
            if dni_match:
                data.dni_number = re.sub(r"[.\s]", "", dni_match.group(1))

        if any(kw in upper for kw in ["APELLIDO", "SURNAME"]):
            if i + 1 < len(lines):
                data.full_name = lines[i + 1]

        if any(kw in upper for kw in ["NOMBRE", "NAME"]) and "APELLIDO" not in upper:
            if i + 1 < len(lines) and data.full_name:
                data.full_name = f"{data.full_name} {lines[i + 1]}"
            elif i + 1 < len(lines):
                data.full_name = lines[i + 1]

        date_match = re.search(r"(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})", line)
        if date_match and any(
            kw in upper for kw in ["NACIMIENTO", "BIRTH", "FECHA"]
        ):
            data.birth_date = date_match.group(1)

        if any(kw in upper for kw in ["SEXO", "SEX"]):
            gender_match = re.search(r"(MASCULINO|FEMENINO|[MFX])\b", upper)
            if gender_match:
                data.gender = gender_match.group(1)

    if not data.dni_number:
        all_numbers = re.findall(r"\b(\d{7,8})\b", raw_text.replace(".", ""))
        if all_numbers:
            data.dni_number = all_numbers[0]

    return data


def extract_document_data(image_path: str) -> DocumentData:
    raw_text = extract_text(image_path)
    return parse_dni_front(raw_text)
