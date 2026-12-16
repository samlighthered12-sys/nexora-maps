from fastapi import Request
from fastapi.responses import JSONResponse


async def manejar_error_general(request: Request, exc: Exception) -> JSONResponse:
    """Respuesta controlada ante errores no previstos."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "error_interno",
            "mensaje": "Ocurrió un error interno controlado.",
            "ruta": str(request.url.path),
        },
    )