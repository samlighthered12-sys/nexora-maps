"""Eventos de inicio y cierre de la aplicación."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

logger = logging.getLogger(__name__)


@asynccontextmanager
async def ciclo_vida(app: FastAPI):
    logger.info("Nexora Maps API iniciando.")

    yield

    logger.info("Nexora Maps API finalizando.")