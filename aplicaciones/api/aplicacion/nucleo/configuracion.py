from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Configuración leída desde variables de entorno y archivo .env local."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    nombre_aplicacion: str = "Nexora Maps API"
    version: str = "0.1.0"
    entorno: str = "desarrollo"
    frontend_url: str = "http://localhost:5173"
    backend_cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def es_produccion(self) -> bool:
        return self.entorno.lower() == "produccion"

    @property
    def origenes_cors(self) -> list[str]:
        origenes = {self.frontend_url}
        if self.backend_cors_origins:
            for origen in self.backend_cors_origins.split(","):
                origen = origen.strip()
                if origen:
                    origenes.add(origen)
        return sorted(o for o in origenes if o)


@lru_cache
def obtener_configuracion() -> Configuracion:
    return Configuracion()