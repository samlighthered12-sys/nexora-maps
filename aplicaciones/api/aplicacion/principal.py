"""Aplicación central de Nexora Maps y Mesa Libre."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from aplicacion.api.v1.enrutador import (
    enrutador_salud_raiz,
    enrutador_v1,
)
from aplicacion.nucleo.configuracion import obtener_configuracion
from aplicacion.nucleo.ciclo_vida import ciclo_vida
from aplicacion.nucleo.errores import (
    manejar_error_general,
    manejar_error_negocio,
)
from aplicacion.nucleo.registro import configurar_registro
from aplicacion.compartido.excepciones import ErrorNegocio

configurar_registro()
configuracion = obtener_configuracion()

app = FastAPI(
    title=configuracion.nombre_aplicacion,
    version=configuracion.version,
    description="API central de Nexora Maps y Mesa Libre.",
    docs_url="/docs" if not configuracion.es_produccion else None,
    redoc_url=None,
    lifespan=ciclo_vida,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=configuracion.origenes_cors,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.add_exception_handler(ErrorNegocio, manejar_error_negocio)
app.add_exception_handler(Exception, manejar_error_general)

app.include_router(enrutador_salud_raiz)
app.include_router(enrutador_v1)


@app.get("/", tags=["inicio"])
async def inicio():
    return {
        "proyecto": "Nexora Maps",
        "servicio": configuracion.nombre_aplicacion,
        "version": configuracion.version,
        "estado": "activo",
        "entorno": configuracion.entorno,
        "documentacion": (
            "/docs" if not configuracion.es_produccion else None
        ),
        "salud": "/salud",
        "api": "/api/v1",
        "aplicaciones": ["Nexora Maps", "Mesa Libre"],
    }


@app.get("/health", tags=["salud"])
async def health():
    return {
        "status": "healthy",
        "service": "nexora-maps-api",
    }