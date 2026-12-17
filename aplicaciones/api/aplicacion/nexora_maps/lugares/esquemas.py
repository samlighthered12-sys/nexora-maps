from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class LugarBase(BaseModel):
    nombre: str = Field(min_length=2, max_length=150)
    categoria: str = Field(min_length=2, max_length=60)
    latitud: float = Field(ge=-90, le=90)
    longitud: float = Field(ge=-180, le=180)
    direccion: str | None = Field(default=None, max_length=250)
    colonia: str | None = Field(default=None, max_length=120)
    codigo_postal: str | None = Field(default=None, max_length=12)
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
    colonia: str | None = Field(default=None, max_length=120)
    codigo_postal: str | None = Field(default=None, max_length=12)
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
    fuente_datos: str | None = None
    identificador_externo: str | None = None
    verificado: bool
    fecha_verificacion: datetime | None = None
    lote_importacion: UUID | None = None
    estado_revision: str
    fecha_creacion: datetime
    fecha_actualizacion: datetime


class LugarEstado(BaseModel):
    activo: bool


class LugarImportar(BaseModel):
    nombre: str = Field(min_length=2, max_length=150)
    latitud: float = Field(ge=-90, le=90)
    longitud: float = Field(ge=-180, le=180)
    direccion: str | None = Field(default=None, max_length=250)
    colonia: str | None = Field(default=None, max_length=120)
    codigo_postal: str | None = Field(default=None, max_length=12)
    ciudad: str | None = Field(default=None, max_length=100)
    estado: str | None = Field(default=None, max_length=100)
    pais: str = Field(default="Mexico", max_length=100)
    descripcion: str | None = Field(default=None, max_length=2000)
    telefono: str | None = Field(default=None, max_length=30)
    sitio_web: str | None = Field(default=None, max_length=300)
    identificador_externo: str | None = Field(default=None, max_length=200)


class LoteImportacionCrear(BaseModel):
    categoria: str = Field(min_length=2, max_length=60)
    fuente_datos: str = Field(min_length=2, max_length=100)
    lugares: list[LugarImportar] = Field(min_length=1, max_length=20)


class LoteImportacionRespuesta(BaseModel):
    identificador_lote: UUID
    categoria: str
    fuente_datos: str
    cantidad: int
    estado: str
    fecha_importacion: datetime
    identificadores: list[UUID]
