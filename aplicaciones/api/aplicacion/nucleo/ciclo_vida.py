
"""Eventos de inicio y cierre de la aplicación."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from aplicacion.infraestructura.base_datos import (
    iniciar_conexion,
    cerrar_conexion,
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def ciclo_vida(app: FastAPI):
    logger.info("Nexora Maps API iniciando.")

    try:
        await iniciar_conexion()
        logger.info("Inicialización completada.")

        yield

    finally:
        await cerrar_conexion()
        logger.info("Nexora Maps API finalizando.")
