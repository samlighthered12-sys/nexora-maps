"""Dependencias de autenticacion y contexto RLS."""

import json
from collections.abc import AsyncGenerator
from typing import Any
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from aplicacion.infraestructura import base_datos
from aplicacion.seguridad.jwt import verificador_jwt


esquema_bearer = HTTPBearer(auto_error=False)


async def obtener_claims(
    credenciales: HTTPAuthorizationCredentials | None = Depends(
        esquema_bearer
    ),
) -> dict[str, Any]:
    """Obtiene y verifica la identidad del usuario."""

    if credenciales is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Se requiere autenticacion.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return await verificador_jwt.verificar(
        credenciales.credentials
    )


async def obtener_usuario_actual(
    claims: dict[str, Any] = Depends(obtener_claims),
) -> dict[str, Any]:
    return {
        "id": claims["sub"],
        "rol": claims["role"],
    }


async def obtener_sesion_rls(
    claims: dict[str, Any] = Depends(obtener_claims),
) -> AsyncGenerator[AsyncSession, None]:
    """Sesion autenticada con identidad JWT aislada por transaccion."""

    fabrica = base_datos.fabrica_sesiones

    if fabrica is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="La base de datos no esta disponible.",
        )

    sesion = fabrica()

    try:
        async with sesion.begin():
            await sesion.execute(
                text("SET LOCAL ROLE authenticated")
            )

            claims_json = json.dumps(
                claims,
                separators=(",", ":"),
            )

            await sesion.execute(
                text(
                    "SELECT set_config("
                    "'request.jwt.claims', :claims, true)"
                ),
                {"claims": claims_json},
            )

            await sesion.execute(
                text(
                    "SELECT set_config("
                    "'request.jwt.claim.sub', :sub, true)"
                ),
                {"sub": claims["sub"]},
            )

            await sesion.execute(
                text(
                    "SELECT set_config("
                    "'request.jwt.claim.role', :rol, true)"
                ),
                {"rol": "authenticated"},
            )

            yield sesion

    finally:
        await sesion.close()


async def obtener_sesion_publica(
) -> AsyncGenerator[AsyncSession | None, None]:
    """
    Sesion publica de solo lectura mediante el rol anon.

    Si no existe una fabrica de sesiones, devuelve None para
    conservar el funcionamiento de las pruebas en memoria.
    """

    fabrica = base_datos.fabrica_sesiones

    if fabrica is None:
        yield None
        return

    sesion = fabrica()

    try:
        async with sesion.begin():
            await sesion.execute(
                text("SET LOCAL ROLE anon")
            )
            yield sesion
    finally:
        await sesion.close()


async def obtener_contexto_escritura(
    credenciales: HTTPAuthorizationCredentials | None = Depends(
        esquema_bearer
    ),
) -> AsyncGenerator[tuple[AsyncSession | None, dict[str, Any] | None], None]:
    """
    Proporciona sesion autenticada para escrituras.

    El modo memoria se conserva cuando no hay una fabrica de
    sesiones. Con PostgreSQL disponible, JWT es obligatorio.
    """

    fabrica = base_datos.fabrica_sesiones

    if fabrica is None:
        yield None, None
        return

    if credenciales is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Se requiere autenticacion.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    claims = await verificador_jwt.verificar(
        credenciales.credentials
    )

    try:
        propietario_id = UUID(claims["sub"])
    except (KeyError, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La identidad del token no es valida.",
        )

    sesion = fabrica()

    try:
        async with sesion.begin():
            await sesion.execute(
                text("SET LOCAL ROLE authenticated")
            )

            claims_json = json.dumps(
                claims,
                separators=(",", ":"),
            )

            await sesion.execute(
                text(
                    "SELECT set_config("
                    "'request.jwt.claims', :claims, true)"
                ),
                {"claims": claims_json},
            )

            await sesion.execute(
                text(
                    "SELECT set_config("
                    "'request.jwt.claim.sub', :sub, true)"
                ),
                {"sub": str(propietario_id)},
            )

            await sesion.execute(
                text(
                    "SELECT set_config("
                    "'request.jwt.claim.role', :rol, true)"
                ),
                {"rol": "authenticated"},
            )

            yield sesion, claims

    finally:
        await sesion.close()
