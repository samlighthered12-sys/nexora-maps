from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from aplicacion.api.v1.enrutador import enrutador_salud_raiz, enrutador_v1
from aplicacion.nucleo.configuracion import obtener_configuracion
from aplicacion.nucleo.errores import manejar_error_general
from aplicacion.nucleo.registro import configurar_registro

configurar_registro()
configuracion = obtener_configuracion()

app = FastAPI(
    title=configuracion.nombre_aplicacion,
    version=configuracion.version,
    docs_url="/docs" if not configuracion.es_produccion else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=configuracion.origenes_cors,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.add_exception_handler(Exception, manejar_error_general)

app.include_router(enrutador_salud_raiz)
app.include_router(enrutador_v1)