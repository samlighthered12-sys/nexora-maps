
"""Configuración de migraciones Alembic para Nexora Maps."""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from aplicacion.infraestructura.base import BaseDatos
from aplicacion.nucleo.configuracion import obtener_configuracion


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

configuracion = obtener_configuracion()

# Metadata que Alembic utilizará para reconocer los modelos.
target_metadata = BaseDatos.metadata


def obtener_url_base_datos() -> str:
    """Obtiene la conexión desde la configuración segura."""

    if configuracion.database_url is None:
        raise RuntimeError(
            "DATABASE_URL no está configurada. "
            "Configura la conexión antes de ejecutar migraciones."
        )

    from aplicacion.infraestructura.base_datos import preparar_url

    return preparar_url(
        configuracion.database_url.get_secret_value()
    )


def ejecutar_migraciones_offline() -> None:
    """Genera migraciones sin abrir una conexión."""

    context.configure(
        url=obtener_url_base_datos(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_schemas=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def ejecutar_migraciones_conexion(conexion) -> None:
    """Configura Alembic con una conexión activa."""

    context.configure(
        connection=conexion,
        target_metadata=target_metadata,
        include_schemas=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def ejecutar_migraciones_async() -> None:
    """Abre la conexión asíncrona para migrar PostgreSQL."""

    url = obtener_url_base_datos()

    argumentos = {
        "statement_cache_size": 0,
    }

    if configuracion.database_ssl:
        argumentos["ssl"] = "require"

    seccion = config.get_section(
        config.config_ini_section
    ) or {}

    seccion["sqlalchemy.url"] = url.replace("%", "%%")

    motor = async_engine_from_config(
        seccion,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        connect_args=argumentos,
    )

    try:
        async with motor.connect() as conexion:
            await conexion.run_sync(
                ejecutar_migraciones_conexion
            )
    finally:
        await motor.dispose()


def ejecutar_migraciones_online() -> None:
    """Ejecuta migraciones con conexión a PostgreSQL."""

    asyncio.run(ejecutar_migraciones_async())


if context.is_offline_mode():
    ejecutar_migraciones_offline()
else:
    ejecutar_migraciones_online()
