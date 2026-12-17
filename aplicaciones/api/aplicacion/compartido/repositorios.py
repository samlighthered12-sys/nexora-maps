"""Contratos de persistencia independientes del proveedor de base de datos."""

from typing import Protocol, TypeVar, Generic

T = TypeVar("T")
ID = TypeVar("ID")


class Repositorio(Protocol, Generic[T, ID]):
    """Contrato mínimo que deberán implementar los repositorios."""

    async def obtener_por_id(self, identificador: ID) -> T | None:
        ...

    async def listar(
        self,
        desplazamiento: int = 0,
        limite: int = 20,
    ) -> list[T]:
        ...

    async def contar(self) -> int:
        ...

    async def crear(self, entidad: T) -> T:
        ...

    async def actualizar(self, identificador: ID, entidad: T) -> T:
        ...

    async def eliminar(self, identificador: ID) -> bool:
        ...