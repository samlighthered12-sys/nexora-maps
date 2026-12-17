
"""Conexión asíncrona con PostgreSQL / Supabase."""

import ssl

from pathlib import Path
from collections.abc import AsyncGenerator
from urllib.parse import urlsplit, urlunsplit

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from aplicacion.nucleo.configuracion import obtener_configuracion


# ============================================================
# CONFIGURACIÓN
# ============================================================

DIRECTORIO_API = Path(__file__).resolve().parents[2]

CERTIFICADO_SUPABASE = (
    DIRECTORIO_API
    / "certificados"
    / "prod-ca-2021.crt"
)

motor = None
fabrica_sesiones = None


# ============================================================
# URL DE CONEXIÓN
# ============================================================

def preparar_url(url: str) -> str:
    """Adapta una URL PostgreSQL al controlador asyncpg."""

    partes = urlsplit(url)

    if partes.scheme in ("postgres", "postgresql"):
        partes = partes._replace(
            scheme="postgresql+asyncpg"
        )

    return urlunsplit(partes)


# ============================================================
# CONFIGURACIÓN SSL
# ============================================================

def crear_contexto_ssl() -> ssl.SSLContext:
    """Configura SSL utilizando el certificado de Supabase."""

    if not CERTIFICADO_SUPABASE.is_file():
        raise FileNotFoundError(
            f"No se encontró el certificado SSL: "
            f"{CERTIFICADO_SUPABASE}"
        )

    contexto = ssl.create_default_context(
        cafile=str(CERTIFICADO_SUPABASE)
    )

    contexto.verify_mode = ssl.CERT_REQUIRED
    contexto.check_hostname = True

    return contexto


# ============================================================
# INICIALIZACIÓN DE LA CONEXIÓN
# ============================================================

async def iniciar_conexion() -> None:
    """Inicializa y verifica la conexión PostgreSQL."""

    global motor, fabrica_sesiones

    configuracion = obtener_configuracion()

    if not configuracion.database_url:
        motor = None
        fabrica_sesiones = None

        print(
            "DATABASE_URL no configurada. "
            "La API funcionará sin persistencia."
        )
        return

    if motor is not None:
        return

    url = preparar_url(
        configuracion.database_url.get_secret_value()
    )

    argumentos_conexion = {
        "statement_cache_size": 0,
    }

    if configuracion.database_ssl:
        argumentos_conexion["ssl"] = crear_contexto_ssl()

    motor = create_async_engine(
        url,
        echo=configuracion.database_echo,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=2,
        connect_args=argumentos_conexion,
    )

    fabrica_sesiones = async_sessionmaker(
        bind=motor,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    try:
        async with motor.connect() as conexion:
            resultado = await conexion.exec_driver_sql(
                "SELECT 1"
            )

            print(
                "Conexión con PostgreSQL establecida:",
                resultado.scalar()
            )

    except Exception:
        await cerrar_conexion()
        raise


# ============================================================
# SESIONES DE BASE DE DATOS
# ============================================================

async def obtener_sesion() -> AsyncGenerator[AsyncSession, None]:
    """Proporciona una sesión de base de datos."""

    if fabrica_sesiones is None:
        raise RuntimeError(
            "La base de datos no está configurada. "
            "Configura DATABASE_URL."
        )

    async with fabrica_sesiones() as sesion:
        yield sesion


# ============================================================
# CIERRE DE CONEXIÓN
# ============================================================

async def cerrar_conexion() -> None:
    """Cierra el motor y libera las conexiones."""

    global motor, fabrica_sesiones

    if motor is not None:
        await motor.dispose()

    motor = None
    fabrica_sesiones = None
