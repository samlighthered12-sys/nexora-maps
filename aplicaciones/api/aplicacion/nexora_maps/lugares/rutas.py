"""Endpoints de lugares de Nexora Maps."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from aplicacion.compartido.paginacion import (
    ParametrosPaginacion,
    RespuestaPaginada,
)
from aplicacion.infraestructura import base_datos
from aplicacion.nexora_maps.lugares.esquemas import (
    LugarActualizar,
    LugarCrear,
    LugarEstado,
    LugarRespuesta,
)
from aplicacion.nexora_maps.lugares.modelos import Lugar
from aplicacion.nexora_maps.lugares.repositorio_postgres import (
    repositorio_lugares_postgres,
)
from aplicacion.nexora_maps.lugares.servicio import (
    ServicioLugares,
    servicio_lugares,
)
from aplicacion.seguridad.dependencias import (
    obtener_contexto_escritura,
    obtener_sesion_publica,
)


def obtener_servicio() -> ServicioLugares:
    """Servicio en memoria utilizado por las pruebas aisladas."""
    return servicio_lugares


enrutador = APIRouter(prefix="/lugares", tags=["Lugares"])


@enrutador.post(
    "",
    response_model=LugarRespuesta,
    status_code=status.HTTP_201_CREATED,
)
async def crear_lugar(
    datos: LugarCrear,
    contexto=Depends(obtener_contexto_escritura),
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    sesion, claims = contexto

    if sesion is None:
        return await servicio.crear(datos)

    propietario_id = UUID(claims["sub"])
    lugar = Lugar(**datos.model_dump())

    return await repositorio_lugares_postgres.crear(
        sesion=sesion,
        lugar=lugar,
        propietario_id=propietario_id,
        es_demo=False,
    )


@enrutador.get(
    "",
    response_model=RespuestaPaginada[LugarRespuesta],
)
async def listar_lugares(
    paginacion: ParametrosPaginacion = Depends(),
    busqueda: str | None = Query(default=None, max_length=150),
    categoria: str | None = Query(default=None, max_length=60),
    ciudad: str | None = Query(default=None, max_length=100),
    activos: bool | None = Query(default=True),
    sesion: AsyncSession | None = Depends(obtener_sesion_publica),
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    filtros = {
        "pagina": paginacion.pagina,
        "limite": paginacion.limite,
        "busqueda": busqueda,
        "categoria": categoria,
        "ciudad": ciudad,
        "activos": activos,
    }

    if sesion is None:
        elementos, total = await servicio.listar(**filtros)
    else:
        elementos, total = await repositorio_lugares_postgres.listar(
            sesion=sesion,
            **filtros,
        )

    return RespuestaPaginada.construir(
        elementos=elementos,
        total=total,
        pagina=paginacion.pagina,
        limite=paginacion.limite,
    )


@enrutador.get(
    "/{identificador}",
    response_model=LugarRespuesta,
)
async def obtener_lugar(
    identificador: UUID,
    sesion: AsyncSession | None = Depends(obtener_sesion_publica),
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    if sesion is None:
        return await servicio.obtener(identificador)

    return await repositorio_lugares_postgres.obtener(
        sesion,
        identificador,
    )


@enrutador.patch(
    "/{identificador}",
    response_model=LugarRespuesta,
)
async def actualizar_lugar(
    identificador: UUID,
    datos: LugarActualizar,
    contexto=Depends(obtener_contexto_escritura),
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    sesion, _claims = contexto
    cambios = datos.model_dump(exclude_unset=True)

    if sesion is None:
        return await servicio.actualizar(
            identificador,
            datos,
        )

    return await repositorio_lugares_postgres.actualizar(
        sesion,
        identificador,
        cambios,
    )


@enrutador.patch(
    "/{identificador}/estado",
    response_model=LugarRespuesta,
)
async def cambiar_estado_lugar(
    identificador: UUID,
    datos: LugarEstado,
    contexto=Depends(obtener_contexto_escritura),
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    sesion, _claims = contexto

    if sesion is None:
        return await servicio.cambiar_estado(
            identificador,
            datos.activo,
        )

    return await repositorio_lugares_postgres.cambiar_estado(
        sesion,
        identificador,
        datos.activo,
    )


@enrutador.delete(
    "/{identificador}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def eliminar_lugar(
    identificador: UUID,
    contexto=Depends(obtener_contexto_escritura),
    servicio: ServicioLugares = Depends(obtener_servicio),
):
    sesion, _claims = contexto

    if sesion is None:
        await servicio.eliminar(identificador)
    else:
        await repositorio_lugares_postgres.eliminar(
            sesion,
            identificador,
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
