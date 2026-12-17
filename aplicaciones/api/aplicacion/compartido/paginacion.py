"""Modelos comunes para respuestas paginadas."""

from pydantic import BaseModel, Field
from typing import Generic, TypeVar

T = TypeVar("T")


class ParametrosPaginacion(BaseModel):
    pagina: int = Field(default=1, ge=1)
    limite: int = Field(default=20, ge=1, le=100)

    @property
    def desplazamiento(self) -> int:
        return (self.pagina - 1) * self.limite


class RespuestaPaginada(BaseModel, Generic[T]):
    elementos: list[T]
    pagina: int
    limite: int
    total: int
    paginas: int

    @classmethod
    def construir(
        cls,
        elementos: list[T],
        pagina: int,
        limite: int,
        total: int,
    ):
        paginas = (total + limite - 1) // limite if total else 0

        return cls(
            elementos=elementos,
            pagina=pagina,
            limite=limite,
            total=total,
            paginas=paginas,
        )