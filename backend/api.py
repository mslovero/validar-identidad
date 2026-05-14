import base64
import os
import tempfile
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from pydantic import BaseModel
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.validator import validate_identity

app = FastAPI(
    title="Identity Validator API",
    description="API para validar identidad mediante foto de DNI y selfie. Diseñada para integrarse con múltiples sistemas.",
    version="1.0.0",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}


def _api_response(data: dict, status_code: int = 200) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": 200 <= status_code < 400,
            "data": data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


def _api_error(detail: str, status_code: int = 400) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "error": {"code": status_code, "message": detail},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return _api_error(exc.detail, exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return _api_error("Parámetros inválidos. Se requieren los campos 'documento' y 'selfie'.", 422)


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return _api_error("Error interno del servidor", 500)


# ── Endpoints ──────────────────────────────────────────────


@app.get("/api/v1/health")
async def health():
    return _api_response({"status": "ok", "version": "1.0.0"})


@app.post("/api/v1/validar")
async def validar_identidad(
    documento: UploadFile = File(..., description="Foto del frente del DNI"),
    selfie: UploadFile = File(..., description="Selfie de la persona"),
):
    files_data = {}
    for upload, name in [(documento, "documento"), (selfie, "selfie")]:
        if upload.content_type not in ALLOWED_TYPES:
            return _api_error(
                f"{name}: formato no soportado ({upload.content_type}). Usar JPEG, PNG o WebP.",
                400,
            )
        content = await upload.read()
        if len(content) > MAX_FILE_SIZE:
            return _api_error(f"{name}: excede el tamaño máximo de 10MB.", 413)
        files_data[name] = content

    request_id = uuid.uuid4().hex[:12]
    tmp_dir = tempfile.mkdtemp()
    doc_path = os.path.join(tmp_dir, "documento" + _ext(documento.filename))
    selfie_path = os.path.join(tmp_dir, "selfie" + _ext(selfie.filename))

    try:
        with open(doc_path, "wb") as f:
            f.write(files_data["documento"])
        with open(selfie_path, "wb") as f:
            f.write(files_data["selfie"])

        result = validate_identity(doc_path, selfie_path)

        return _api_response({
            "request_id": request_id,
            "status": result.status.value,
            "scores": {
                "overall": result.overall_score,
                "ocr": result.ocr_score,
                "face": result.face_score,
            },
            "dni_valid": result.dni_valid,
            "extracted": result.details.get("extracted", {}),
        })

    except FileNotFoundError as e:
        return _api_error(str(e), 400)
    except ValueError as e:
        return _api_error(str(e), 422)
    finally:
        for path in [doc_path, selfie_path]:
            if os.path.exists(path):
                os.remove(path)
        if os.path.exists(tmp_dir):
            os.rmdir(tmp_dir)


class ValidarBase64Request(BaseModel):
    documento: str
    selfie: str


@app.post("/api/v1/validar/base64")
async def validar_identidad_base64(body: ValidarBase64Request):
    """Endpoint para mobile: recibe imágenes en base64."""
    files_data = {}
    for field, name in [(body.documento, "documento"), (body.selfie, "selfie")]:
        raw = field
        if "," in raw:
            raw = raw.split(",", 1)[1]
        try:
            decoded = base64.b64decode(raw)
        except Exception:
            return _api_error(f"{name}: base64 inválido.", 400)
        if len(decoded) > MAX_FILE_SIZE:
            return _api_error(f"{name}: excede el tamaño máximo de 10MB.", 413)
        files_data[name] = decoded

    request_id = uuid.uuid4().hex[:12]
    tmp_dir = tempfile.mkdtemp()
    doc_path = os.path.join(tmp_dir, "documento.jpg")
    selfie_path = os.path.join(tmp_dir, "selfie.jpg")

    try:
        with open(doc_path, "wb") as f:
            f.write(files_data["documento"])
        with open(selfie_path, "wb") as f:
            f.write(files_data["selfie"])

        result = validate_identity(doc_path, selfie_path)

        return _api_response({
            "request_id": request_id,
            "status": result.status.value,
            "scores": {
                "overall": result.overall_score,
                "ocr": result.ocr_score,
                "face": result.face_score,
            },
            "dni_valid": result.dni_valid,
            "extracted": result.details.get("extracted", {}),
        })

    except FileNotFoundError as e:
        return _api_error(str(e), 400)
    except ValueError as e:
        return _api_error(str(e), 422)
    finally:
        for path in [doc_path, selfie_path]:
            if os.path.exists(path):
                os.remove(path)
        if os.path.exists(tmp_dir):
            os.rmdir(tmp_dir)


def _ext(filename: str | None) -> str:
    if filename and "." in filename:
        return "." + filename.rsplit(".", 1)[1].lower()
    return ".jpg"
