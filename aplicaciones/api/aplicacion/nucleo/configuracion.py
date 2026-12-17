from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Configuracion central de Nexora Maps y Mesa Libre."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    nombre_aplicacion: str = "Nexora Maps API"
    version: str = "0.1.0"
    entorno: str = "desarrollo"

    frontend_url: str = "http://localhost:5173"
    backend_cors_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173"
    )

    database_url: SecretStr | None = None
    database_ssl: bool = True
    database_echo: bool = False

    supabase_url: str = (
        "https://jvcazmbkpafdxddxgdva.supabase.co"
    )

    jwt_issuer: str = (
        "https://jvcazmbkpafdxddxgdva.supabase.co/auth/v1"
    )
    jwt_audience: str = "authenticated"

    @property
    def jwt_jwks_url(self) -> str:
        return (
            self.supabase_url.rstrip("/")
            + "/auth/v1/.well-known/jwks.json"
        )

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
