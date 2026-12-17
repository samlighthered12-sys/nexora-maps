from datetime import datetime, timezone
from uuid import UUID, uuid4
from dataclasses import dataclass, field


@dataclass
class Lugar:
    nombre: str
    categoria: str
    latitud: float
    longitud: float
    direccion: str | None = None
    ciudad: str | None = None
    estado: str | None = None
    pais: str = "Mexico"
    descripcion: str | None = None
    telefono: str | None = None
    sitio_web: str | None = None
    colonia: str | None = None
    codigo_postal: str | None = None
    fuente_datos: str | None = None
    identificador_externo: str | None = None
    verificado: bool = False
    fecha_verificacion: datetime | None = None
    lote_importacion: UUID | None = None
    estado_revision: str = "pendiente"
    activo: bool = True
    identificador: UUID = field(default_factory=uuid4)
    fecha_creacion: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    fecha_actualizacion: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
