"""Genera imágenes de prueba sintéticas para testear el pipeline."""
import numpy as np
import cv2

def create_dni_image(path: str):
    img = np.ones((400, 640, 3), dtype=np.uint8) * 240

    cv2.rectangle(img, (20, 20), (620, 380), (200, 200, 200), 2)

    cv2.putText(img, "REPUBLICA ARGENTINA", (120, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 150), 2)
    cv2.putText(img, "DNI", (280, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 150), 2)

    cv2.putText(img, "APELLIDO / SURNAME", (40, 150),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
    cv2.putText(img, "PEREZ", (40, 180),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

    cv2.putText(img, "NOMBRE / NAME", (40, 220),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
    cv2.putText(img, "JUAN CARLOS", (40, 250),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

    cv2.putText(img, "DNI 30123456", (40, 300),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

    cv2.putText(img, "FECHA NACIMIENTO 15/03/1985", (40, 340),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    cv2.putText(img, "SEXO M", (40, 370),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)

    # Cara sintética (óvalo con rasgos básicos)
    cx, cy = 520, 220
    cv2.ellipse(img, (cx, cy), (60, 80), 0, 0, 360, (180, 150, 130), -1)
    cv2.ellipse(img, (cx - 20, cy - 15), (8, 5), 0, 0, 360, (50, 50, 50), -1)
    cv2.ellipse(img, (cx + 20, cy - 15), (8, 5), 0, 0, 360, (50, 50, 50), -1)
    cv2.ellipse(img, (cx, cy + 25), (15, 8), 0, 0, 180, (50, 50, 50), 2)

    cv2.imwrite(path, img)


def create_selfie_image(path: str):
    img = np.ones((480, 480, 3), dtype=np.uint8) * 200

    cx, cy = 240, 200
    cv2.ellipse(img, (cx, cy), (90, 120), 0, 0, 360, (180, 150, 130), -1)
    cv2.ellipse(img, (cx - 30, cy - 20), (12, 7), 0, 0, 360, (50, 50, 50), -1)
    cv2.ellipse(img, (cx + 30, cy - 20), (12, 7), 0, 0, 360, (50, 50, 50), -1)
    cv2.ellipse(img, (cx, cy + 10), (8, 12), 0, 0, 360, (120, 100, 90), -1)
    cv2.ellipse(img, (cx, cy + 40), (20, 10), 0, 0, 180, (50, 50, 50), 2)

    cv2.imwrite(path, img)


if __name__ == "__main__":
    create_dni_image("samples/dni_test.jpg")
    create_selfie_image("samples/selfie_test.jpg")
    print("Imágenes de prueba creadas en samples/")
