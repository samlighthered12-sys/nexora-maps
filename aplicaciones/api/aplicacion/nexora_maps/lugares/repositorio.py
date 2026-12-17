import asyncio
from uuid import UUID
from datetime import datetime, timezone

from aplicacion.nexora_maps.lugares.modelos import Lugar
from aplicacion.compartido.excepciones import (
    RecursoNoEncontrado,
    RecursoDuplicado,
)


class RepositorioLugares:
    """Repositorio temporal. Se sustituira por PostgreSQL/PostGIS."""

    def __init__(self):
        self._lugares: dict[UUID, Lugar] = {}
        self._lock = asyncio.Lock()

    async def crear(self, lugar: Lugar) -> Lugar:
        async with self._lock:
            for existente in self._lugares.values():
                if (
                    existente.nombre.casefold() == lugar.nombre.casefold()
                    and existente.ciudad == lugar.ciudad
                    and existente.direccion == lugar.direccion
                ):
                    raise RecursoDuplicado("El lugar ya existe.")

            self._lugares[lugar.identificador] = lugar
            return lugar

    async def obtener(self, identificador: UUID) -> Lugar:
        async with self._lock:
            lugar = self._lugares.get(identificador)
            if lugar is None:
                raise RecursoNoEncontrado("Lugar no encontrado.")
            return lugar

    async def listar(
        self,
        pagina: int = 1,
        limite: int = 20,
        busqueda: str | None = None,
        categoria: str | None = None,
        ciudad: str | None = None,
        activos: bool | None = True,
    ) -> tuple[list[Lugar], int]:
        async with self._lock:
            resultados = list(self._lugares.values())

            if activos is not None:
                resultados = [x for x in resultados if x.activo == activos]

            if busqueda:
                termino = busqueda.casefold()
                resultados = [
                    x for x in resultados
                    if termino in x.nombre.casefold()
                    or termino in (x.descripcion or "").casefold()
                ]

            if categoria:
                resultados = [
                    x for x in resultados
                    if x.categoria.casefold() == categoria.casefold()
                ]

            if ciudad:
                resultados = [
                    x for x in resultados
                    if (x.ciudad or "").casefold() == ciudad.casefold()
                ]

            total = len(resultados)
            inicio = (pagina - 1) * limite
            return resultados[inicio:inicio + limite], total

    async def actualizar(self, identificador: UUID, cambios: dict) -> Lugar:
        async with self._lock:
            lugar = self._lugares.get(identificador)
            if lugar is None:
                raise RecursoNoEncontrado("Lugar no encontrado.")

            if cambios:
                for campo, valor in cambios.items():
                    setattr(lugar, campo, valor)
                lugar.fecha_actualizacion = datetime.now(timezone.utc)

            return lugar

    async def cambiar_estado(self, identificador: UUID, activo: bool) -> Lugar:
        return await self.actualizar(identificador, {"activo": activo})

    async def eliminar(self, identificador: UUID) -> None:
        await self.cambiar_estado(identificador, False)


repositorio_lugares = RepositorioLugares()
