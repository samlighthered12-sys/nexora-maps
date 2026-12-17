from fastapi import APIRouter, Depends, status

from aplicacion.nexora_maps.lugares.esquemas import (
    LoteImportacionCrear,
    LoteImportacionRespuesta,
)
from aplicacion.nexora_maps.catalogo.servicio import (
    ServicioCatalogo,
    servicio_catalogo,
)


def obtener_servicio_catalogo() -> ServicioCatalogo:
    return servicio_catalogo


enrutador = APIRouter(prefix="/catalogo", tags=["Catálogo"])


@enrutador.get("/categorias")
async def listar_categorias(
    servicio: ServicioCatalogo = Depends(obtener_servicio_catalogo),
):
    return {"total": len(servicio.listar_categorias()),
            "categorias": servicio.listar_categorias()}


@enrutador.post(
    "/lotes",
    response_model=LoteImportacionRespuesta,
    status_code=status.HTTP_201_CREATED,
)
async def importar_lote(
    datos: LoteImportacionCrear,
    servicio: ServicioCatalogo = Depends(obtener_servicio_catalogo),
):
    return await servicio.importar_lote(datos)
