"""Reglas de negocio para la gestión de usuarios."""

from datetime import datetime, timezone
from uuid import UUID

from aplicacion.compartido.excepciones import (
    RecursoDuplicado,
    RecursoNoEncontrado,
)
from aplicacion.compartido.paginacion import RespuestaPaginada
from aplicacion.usuarios.esquemas import UsuarioCrear, UsuarioActualizar
from aplicacion.usuarios.modelos import Usuario
from aplicacion.usuarios.repositorio import (
    RepositorioUsuariosMemoria,
    repositorio_usuarios,
)


class ServicioUsuarios:
    def __init__(self, repositorio: RepositorioUsuariosMemoria):
        self.repositorio = repositorio

    def registrar(self, datos: UsuarioCrear) -> Usuario:
        if self.repositorio.obtener_por_correo(datos.correo):
            raise RecursoDuplicado("El correo electrónico ya está registrado.")

        if self.repositorio.obtener_por_nombre_usuario(datos.nombre_usuario):
            raise RecursoDuplicado("El nombre de usuario ya está ocupado.")

        usuario = Usuario(**datos.model_dump())
        return self.repositorio.crear(usuario)

    def obtener(self, identificador: UUID) -> Usuario:
        usuario = self.repositorio.obtener_por_id(identificador)

        if usuario is None:
            raise RecursoNoEncontrado("No se encontró el usuario.")

        return usuario

    def listar(
        self,
        pagina: int = 1,
        limite: int = 20,
    ) -> RespuestaPaginada[Usuario]:
        desplazamiento = (pagina - 1) * limite

        return RespuestaPaginada.construir(
            elementos=self.repositorio.listar(desplazamiento, limite),
            pagina=pagina,
            limite=limite,
            total=self.repositorio.contar(),
        )

    def actualizar(
        self,
        identificador: UUID,
        cambios: UsuarioActualizar,
    ) -> Usuario:
        usuario = self.obtener(identificador)
        datos = cambios.model_dump(exclude_unset=True)

        if "nombre" in datos and datos["nombre"] is None:
            raise ValueError("El nombre no puede quedar vacío.")

        if "apellido" in datos and datos["apellido"] is None:
            raise ValueError("El apellido no puede quedar vacío.")

        if "nombre_usuario" in datos and datos["nombre_usuario"] is None:
            raise ValueError("El nombre de usuario no puede quedar vacío.")

        nuevo_nombre = datos.get("nombre_usuario")
        if nuevo_nombre and nuevo_nombre != usuario.nombre_usuario:
            existente = self.repositorio.obtener_por_nombre_usuario(nuevo_nombre)
            if existente:
                raise RecursoDuplicado("El nombre de usuario ya está ocupado.")

        actualizado = Usuario.model_validate({
            **usuario.model_dump(),
            **datos,
            "actualizado_en": datetime.now(timezone.utc),
        })

        return self.repositorio.actualizar(actualizado)

    def cambiar_estado(self, identificador: UUID, activo: bool) -> Usuario:
        usuario = self.obtener(identificador)

        actualizado = Usuario.model_validate({
            **usuario.model_dump(),
            "activo": activo,
            "actualizado_en": datetime.now(timezone.utc),
        })

        return self.repositorio.actualizar(actualizado)

    def eliminar(self, identificador: UUID) -> None:
        self.obtener(identificador)
        self.repositorio.eliminar(identificador)


servicio_usuarios = ServicioUsuarios(repositorio_usuarios)