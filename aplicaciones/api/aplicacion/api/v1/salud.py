from fastapi import APIRouter

from aplicacion.nucleo.configuracion import obtener_configuracion

enrutador = APIRouter(tags=["salud"])


@enrutador.get("/salud")
def obtener_salud() -> dict[str, str]:
    configuracion = obtener_configuracion()
    return {
        "estado": "ok",
        "servicio": "nexora-maps-api",
        "version": configuracion.version,
        "entorno": configuracion.entorno,
    }