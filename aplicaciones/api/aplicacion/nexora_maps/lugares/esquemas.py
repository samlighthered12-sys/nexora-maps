from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class LugarBase(BaseModel):
    nombre: str = Field(min_length=2, max_length=150)
    categoria: str = Field(min_length=2, max_length=60)
    latitud: float = Field(ge=-90, le=90)
    longitud: float = Field(ge=-180, le=180)
    direccion: str | None = Field(default=None, max_length=250)
    ciudad: str | None = Field(default=None, max_length=100)
    estado: str | None = Field(default=None, max_length=100)
    pais: str = Field(default="Mexico", max_length=100)
    descripcion: str | None = Field(default=None, max_length=2000)
    telefono: str | None = Field(default=None, max_length=30)
    sitio_web: str | None = Field(default=None, max_length=300)


class LugarCrear(LugarBase):
    pass


class LugarActualizar(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=150)
    categoria: str | None = Field(default=None, min_length=2, max_length=60)
    latitud: float | None = Field(default=None, ge=-90, le=90)
    longitud: float | None = Field(default=None, ge=-180, le=180)
    direccion: str | None = Field(default=None, max_length=250)
    ciudad: str | None = Field(default=None, max_length=100)
    estado: str | None = Field(default=None, max_length=100)
    pais: str | None = Field(default=None, max_length=100)
    descripcion: str | None = Field(default=None, max_length=2000)
    telefono: str | None = Field(default=None, max_length=30)
    sitio_web: str | None = Field(default=None, max_length=300)


class LugarRespuesta(LugarBase):
    model_config = ConfigDict(from_attributes=True)

    identificador: UUID
    activo: bool
    fecha_creacion: datetime
    fecha_actualizacion: datetime


class LugarEstado(BaseModel):
    activo: bool
