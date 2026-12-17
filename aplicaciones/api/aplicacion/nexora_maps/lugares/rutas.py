from uuid import UUID
from fastapi import APIRouter, Depends, Query, Response, status

from aplicacion.nexora_maps.lugares.esquemas import (
    LugarCrear,
    LugarActualizar,
    LugarRespuesta,
    LugarEstado,
)
from aplicacion.nexora_maps.lugares.servicio import (
    ServicioLugares,
    servicio_lugares,
)
from aplicacion.compartido.paginacion import (
    ParametrosPaginacion,
    RespuestaPaginada,
)


def obtener_servicio() -> ServicioLugares:
    return servicio_lugares


enrutador = APIRouter(prefix="/lugares", tags=["Lugares"])


@enrutador.post(
    "",
    response_model=LugarRespuesta,
    status_code=status.HTTP_201_CREATED,
)
async def crear_lugar(
    datos: LugarCrear,
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    return await servicio.crear(datos)


@enrutador.get("", response_model=RespuestaPaginada[LugarRespuesta])
async def listar_lugares(
    paginacion: ParametrosPaginacion = Depends(),
    busqueda: str | None = Query(default=None, max_length=150),
    categoria: str | None = Query(default=None, max_length=60),
    ciudad: str | None = Query(default=None, max_length=100),
    activos: bool | None = Query(default=True),
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    elementos, total = await servicio.listar(
        pagina=paginacion.pagina,
        limite=paginacion.limite,
        busqueda=busqueda,
        categoria=categoria,
        ciudad=ciudad,
        activos=activos,
    )
    return RespuestaPaginada.construir(
        elementos=elementos,
        total=total,
        pagina=paginacion.pagina,
        limite=paginacion.limite,
    )


@enrutador.get("/{identificador}", response_model=LugarRespuesta)
async def obtener_lugar(
    identificador: UUID,
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    return await servicio.obtener(identificador)


@enrutador.patch("/{identificador}", response_model=LugarRespuesta)
async def actualizar_lugar(
    identificador: UUID,
    datos: LugarActualizar,
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    return await servicio.actualizar(identificador, datos)


@enrutador.patch("/{identificador}/estado", response_model=LugarRespuesta)
async def cambiar_estado_lugar(
    identificador: UUID,
    datos: LugarEstado,
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    return await servicio.cambiar_estado(identificador, datos.activo)


@enrutador.delete("/{identificador}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_lugar(
    identificador: UUID,
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    await servicio.eliminar(identificador)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
