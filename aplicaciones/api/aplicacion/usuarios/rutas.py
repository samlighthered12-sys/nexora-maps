"""Endpoints HTTP de usuarios y perfiles."""

from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from aplicacion.usuarios.esquemas import (
    UsuarioActualizar,
    UsuarioCrear,
    UsuarioEstado,
    UsuarioRespuesta,
)
from aplicacion.usuarios.servicio import servicio_usuarios

enrutador = APIRouter(
    prefix="/usuarios",
    tags=["usuarios"],
)


@enrutador.post(
    "",
    response_model=UsuarioRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def registrar_usuario(datos: UsuarioCrear):
    return servicio_usuarios.registrar(datos)


@enrutador.get("")
def listar_usuarios(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=20, ge=1, le=100),
):
    return servicio_usuarios.listar(pagina, limite)


@enrutador.get("/{identificador}", response_model=UsuarioRespuesta)
def obtener_usuario(identificador: UUID):
    return servicio_usuarios.obtener(identificador)


@enrutador.patch("/{identificador}", response_model=UsuarioRespuesta)
def actualizar_usuario(
    identificador: UUID,
    cambios: UsuarioActualizar,
):
    return servicio_usuarios.actualizar(identificador, cambios)


@enrutador.patch(
    "/{identificador}/estado",
    response_model=UsuarioRespuesta,
)
def cambiar_estado_usuario(
    identificador: UUID,
    estado: UsuarioEstado,
):
    return servicio_usuarios.cambiar_estado(identificador, estado.activo)


@enrutador.delete(
    "/{identificador}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar_usuario(identificador: UUID):
    servicio_usuarios.eliminar(identificador)
    return Response(status_code=status.HTTP_204_NO_CONTENT)