from fastapi import APIRouter
from aplicacion.api.v1 import salud
from aplicacion.nexora_maps.lugares import rutas as rutas_lugares

enrutador_v1 = APIRouter(prefix="/api/v1")
enrutador_v1.include_router(salud.enrutador)
enrutador_v1.include_router(rutas_lugares.enrutador)

enrutador_salud_raiz = APIRouter()
enrutador_salud_raiz.include_router(salud.enrutador)
