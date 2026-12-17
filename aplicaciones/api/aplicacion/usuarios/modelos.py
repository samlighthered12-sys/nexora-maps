"""Modelos internos de usuarios."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class Usuario(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: UUID = Field(default_factory=uuid4)
    nombre: str = Field(min_length=2, max_length=60)
    apellido: str = Field(min_length=2, max_length=80)
    correo: str
    nombre_usuario: str = Field(min_length=3, max_length=30)
    biografia: str | None = Field(default=None, max_length=300)
    avatar_url: str | None = Field(default=None, max_length=1000)
    activo: bool = True
    creado_en: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    actualizado_en: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )