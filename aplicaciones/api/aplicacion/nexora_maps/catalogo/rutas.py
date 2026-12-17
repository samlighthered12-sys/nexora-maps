"""Rutas HTTP del catálogo."""

from typing import Literal

from fastapi import APIRouter, Depends, Query, status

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


enrutador = APIRouter(
    prefix="/catalogo",
    tags=["Catálogo"],
)


@enrutador.get("/categorias")
async def listar_categorias(
    idioma: Literal["es", "en"] = Query(default="es"),
    aplicacion: Literal[
        "nexora_maps",
        "mesa_libre",
    ] = Query(default="nexora_maps"),
    servicio: ServicioCatalogo = Depends(
        obtener_servicio_catalogo
    ),
):
    categorias = await servicio.listar_categorias(
        idioma=idioma,
        aplicacion=aplicacion,
    )

    return {
        "total": len(categorias),
        "categorias": categorias,
    }


@enrutador.post(
    "/lotes",
    response_model=LoteImportacionRespuesta,
    status_code=status.HTTP_201_CREATED,
)
async def importar_lote(
    datos: LoteImportacionCrear,
    servicio: ServicioCatalogo = Depends(
        obtener_servicio_catalogo
    ),
):
    return await servicio.importar_lote(datos)
