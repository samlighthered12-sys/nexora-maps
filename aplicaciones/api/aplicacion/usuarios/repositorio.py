"""Almacenamiento temporal de usuarios.

Este repositorio permite desarrollar y probar la lógica sin Supabase.
Los datos se pierden al reiniciar el proceso.
"""

from threading import RLock
from uuid import UUID

from aplicacion.usuarios.modelos import Usuario


class RepositorioUsuariosMemoria:
    def __init__(self):
        self._usuarios: dict[UUID, Usuario] = {}
        self._bloqueo = RLock()

    def obtener_por_id(self, identificador: UUID) -> Usuario | None:
        with self._bloqueo:
            return self._usuarios.get(identificador)

    def obtener_por_correo(self, correo: str) -> Usuario | None:
        with self._bloqueo:
            return next(
                (u for u in self._usuarios.values() if u.correo == correo),
                None,
            )

    def obtener_por_nombre_usuario(self, nombre: str) -> Usuario | None:
        with self._bloqueo:
            return next(
                (u for u in self._usuarios.values()
                 if u.nombre_usuario == nombre),
                None,
            )

    def listar(self, desplazamiento: int = 0, limite: int = 20) -> list[Usuario]:
        with self._bloqueo:
            usuarios = sorted(
                self._usuarios.values(),
                key=lambda u: u.creado_en,
                reverse=True,
            )
            return usuarios[desplazamiento:desplazamiento + limite]

    def contar(self) -> int:
        with self._bloqueo:
            return len(self._usuarios)

    def crear(self, usuario: Usuario) -> Usuario:
        with self._bloqueo:
            self._usuarios[usuario.id] = usuario
            return usuario

    def actualizar(self, usuario: Usuario) -> Usuario:
        with self._bloqueo:
            self._usuarios[usuario.id] = usuario
            return usuario

    def eliminar(self, identificador: UUID) -> bool:
        with self._bloqueo:
            return self._usuarios.pop(identificador, None) is not None


repositorio_usuarios = RepositorioUsuariosMemoria()