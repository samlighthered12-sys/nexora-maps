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
    activo: bool = True
    identificador: UUID = field(default_factory=uuid4)
    fecha_creacion: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    fecha_actualizacion: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
