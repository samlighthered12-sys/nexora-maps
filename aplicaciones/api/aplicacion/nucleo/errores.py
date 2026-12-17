"""Manejadores centralizados de errores HTTP."""

import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from aplicacion.compartido.excepciones import ErrorNegocio

logger = logging.getLogger(__name__)


async def manejar_error_negocio(
    request: Request,
    exc: ErrorNegocio,
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.estado_http,
        content={
            "error": exc.codigo,
            "mensaje": exc.mensaje,
            "ruta": request.url.path,
        },
    )


async def manejar_error_general(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception(
        "Error interno en %s",
        request.url.path,
        exc_info=exc,
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": "error_interno",
            "mensaje": "Ocurrió un error interno en el servidor.",
            "ruta": request.url.path,
        },
    )