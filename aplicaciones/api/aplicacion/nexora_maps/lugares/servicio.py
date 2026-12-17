from uuid import UUID

from aplicacion.nexora_maps.lugares.modelos import Lugar
from aplicacion.nexora_maps.lugares.esquemas import (
    LugarCrear,
    LugarActualizar,
)
from aplicacion.nexora_maps.lugares.repositorio import (
    RepositorioLugares,
    repositorio_lugares,
)


class ServicioLugares:
    def __init__(self, repositorio: RepositorioLugares):
        self.repositorio = repositorio

    async def crear(self, datos: LugarCrear) -> Lugar:
        lugar = Lugar(**datos.model_dump())
        return await self.repositorio.crear(lugar)

    async def obtener(self, identificador: UUID) -> Lugar:
        return await self.repositorio.obtener(identificador)

    async def listar(self, **filtros):
        return await self.repositorio.listar(**filtros)

    async def actualizar(
        self,
        identificador: UUID,
        datos: LugarActualizar,
    ) -> Lugar:
        cambios = datos.model_dump(exclude_unset=True)
        return await self.repositorio.actualizar(identificador, cambios)

    async def cambiar_estado(self, identificador: UUID, activo: bool):
        return await self.repositorio.cambiar_estado(identificador, activo)

    async def eliminar(self, identificador: UUID):
        await self.repositorio.eliminar(identificador)


servicio_lugares = ServicioLugares(repositorio_lugares)
