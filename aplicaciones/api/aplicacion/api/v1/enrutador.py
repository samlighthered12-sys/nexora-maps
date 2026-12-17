from fastapi import APIRouter

from aplicacion.api.v1 import salud
from aplicacion.usuarios import rutas as rutas_usuarios
from aplicacion.nexora_maps.lugares import rutas as rutas_lugares
from aplicacion.nexora_maps.catalogo import rutas as rutas_catalogo
from aplicacion.seguridad import rutas as rutas_seguridad

enrutador_v1 = APIRouter(prefix="/api/v1")

enrutador_v1.include_router(salud.enrutador)
enrutador_v1.include_router(rutas_seguridad.enrutador)
enrutador_v1.include_router(rutas_usuarios.enrutador)
enrutador_v1.include_router(rutas_lugares.enrutador)
enrutador_v1.include_router(rutas_catalogo.enrutador)

enrutador_salud_raiz = APIRouter()
enrutador_salud_raiz.include_router(salud.enrutador)
