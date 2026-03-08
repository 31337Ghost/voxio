import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response
import uvicorn

from app.config import settings
from app.schemas import HealthResponse, ReadyResponse, SpeechRequest
from app.tts_backend import TTSBackendError, backend

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("voxio")

app = FastAPI(title="Voxio", version="0.1.0")


def error_response(status_code: int, message: str, err_type: str, code: str, param: str | None = None) -> JSONResponse:
    payload = {
        "error": {
            "message": message,
            "type": err_type,
            "code": code,
        }
    }
    if param is not None:
        payload["error"]["param"] = param
    return JSONResponse(status_code=status_code, content=payload)


@app.on_event("startup")
def on_startup() -> None:
    if settings.preload_model:
        logger.info("Preloading model backend...")
        try:
            backend.load()
        except TTSBackendError as exc:
            logger.exception("Backend preload failed")
            raise RuntimeError(str(exc)) from exc


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/ready", response_model=ReadyResponse)
def ready() -> ReadyResponse:
    return ReadyResponse(
        status="ready",
        model_loaded=backend.loaded,
        model=settings.model_name,
        voice=settings.default_voice,
    )


@app.post("/v1/audio/speech")
def speech(request: SpeechRequest) -> Response:
    if request.model != settings.model_name:
        return error_response(
            status_code=400,
            message=f"Unsupported model '{request.model}'. Use '{settings.model_name}'.",
            err_type="invalid_request_error",
            code="unsupported_model",
            param="model",
        )

    text = request.input.strip()
    if not text:
        return error_response(
            status_code=400,
            message="Input text is empty.",
            err_type="invalid_request_error",
            code="empty_input",
            param="input",
        )

    if len(text) > settings.max_input_chars:
        return error_response(
            status_code=400,
            message=f"Input is too long. Max chars: {settings.max_input_chars}.",
            err_type="invalid_request_error",
            code="input_too_long",
            param="input",
        )

    if request.voice != settings.default_voice:
        return error_response(
            status_code=400,
            message=f"Unsupported voice '{request.voice}'. Use '{settings.default_voice}'.",
            err_type="invalid_request_error",
            code="unsupported_voice",
            param="voice",
        )

    if request.response_format.lower() != "wav":
        return error_response(
            status_code=400,
            message="Only 'wav' response_format is supported in MVP.",
            err_type="invalid_request_error",
            code="unsupported_format",
            param="response_format",
        )

    try:
        audio_bytes = backend.synthesize_wav(text=text, speed=request.speed)
    except TTSBackendError as exc:
        logger.exception("TTS synthesis failed")
        return error_response(
            status_code=500,
            message=str(exc),
            err_type="server_error",
            code="tts_synthesis_failed",
        )

    return Response(content=audio_bytes, media_type="audio/wav")


if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.host, port=settings.port, log_level=settings.log_level.lower())
