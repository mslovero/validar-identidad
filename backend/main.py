import json
import sys

from app.validator import validate_identity


def main():
    if len(sys.argv) != 3:
        print("Uso: python main.py <imagen_dni> <imagen_selfie>")
        print("  imagen_dni   - Foto del frente del DNI")
        print("  imagen_selfie - Selfie de la persona")
        sys.exit(1)

    document_path = sys.argv[1]
    selfie_path = sys.argv[2]

    print("Validando identidad...")
    print(f"  Documento: {document_path}")
    print(f"  Selfie:    {selfie_path}")
    print()

    try:
        result = validate_identity(document_path, selfie_path)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error de validación: {e}")
        sys.exit(1)

    print(f"Estado:         {result.status.value}")
    print(f"Score general:  {result.overall_score:.2%}")
    print(f"Score OCR:      {result.ocr_score:.2%}")
    print(f"Score facial:   {result.face_score:.2%}")
    print(f"DNI válido:     {'Sí' if result.dni_valid else 'No'}")
    print()

    if result.details:
        if result.details.get("extracted"):
            print("Datos extraídos del documento:")
            for key, val in result.details["extracted"].items():
                print(f"  {key}: {val}")

        if result.details.get("face_warning"):
            print(f"\nAdvertencia: {result.details['face_warning']}")

    print(f"\nResultado completo (JSON):")
    output = {
        "status": result.status.value,
        "overall_score": result.overall_score,
        "ocr_score": result.ocr_score,
        "face_score": result.face_score,
        "dni_valid": result.dni_valid,
        "extracted": result.details.get("extracted", {}),
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
