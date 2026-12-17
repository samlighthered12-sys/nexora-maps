"""Verificacion de JWT de Supabase mediante claves publicas JWKS."""

import asyncio
import time
from typing import Any
from uuid import UUID

import httpx
import jwt

from fastapi import HTTPException, status

from aplicacion.nucleo.configuracion import obtener_configuracion


class VerificadorJWT:
    """Verifica tokens ES256 y mantiene una cache de claves publicas."""

    def __init__(self):
        self._claves: dict[str, dict[str, Any]] = {}
        self._ultima_actualizacion = 0.0
        self._bloqueo = asyncio.Lock()
        self._duracion_cache = 3600

    async def _descargar_claves(self, forzar: bool = False):
        async with self._bloqueo:
            vigente = (
                self._claves
                and time.monotonic() - self._ultima_actualizacion
                < self._duracion_cache
            )

            if vigente and not forzar:
                return

            configuracion = obtener_configuracion()

            try:
                async with httpx.AsyncClient(timeout=10.0) as cliente:
                    respuesta = await cliente.get(
                        configuracion.jwt_jwks_url
                    )
                    respuesta.raise_for_status()
                    datos = respuesta.json()

            except (httpx.HTTPError, ValueError) as error:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="No fue posible consultar las claves de autenticacion.",
                ) from error

            claves = datos.get("keys", [])

            if not isinstance(claves, list):
                raise HTTPException(
                    status_code=503,
                    detail="Respuesta JWKS invalida.",
                )

            nuevas = {}

            for clave in claves:
                if (
                    isinstance(clave, dict)
                    and clave.get("kty") == "EC"
                    and clave.get("crv") == "P-256"
                    and clave.get("alg") == "ES256"
                    and clave.get("use") in (None, "sig")
                    and isinstance(clave.get("kid"), str)
                ):
                    nuevas[clave["kid"]] = clave

            if not nuevas:
                raise HTTPException(
                    status_code=503,
                    detail="No se encontraron claves ES256 validas.",
                )

            self._claves = nuevas
            self._ultima_actualizacion = time.monotonic()

    async def _obtener_clave(self, kid: str):
        await self._descargar_claves()

        clave = self._claves.get(kid)

        if clave is None:
            await self._descargar_claves(forzar=True)
            clave = self._claves.get(kid)

        if clave is None:
            raise HTTPException(
                status_code=401,
                detail="La clave de firma del token no es reconocida.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        try:
            return jwt.PyJWK.from_dict(
                clave,
                algorithm="ES256",
            ).key

        except (jwt.PyJWTError, ValueError, TypeError) as error:
            raise HTTPException(
                status_code=401,
                detail="No se pudo interpretar la clave publica.",
            ) from error

    async def verificar(self, token: str) -> dict[str, Any]:
        try:
            encabezado = jwt.get_unverified_header(token)

            if encabezado.get("alg") != "ES256":
                raise HTTPException(
                    status_code=401,
                    detail="Algoritmo JWT no permitido.",
                )

            kid = encabezado.get("kid")

            if not isinstance(kid, str):
                raise HTTPException(
                    status_code=401,
                    detail="El token no contiene identificador de clave.",
                )

            clave = await self._obtener_clave(kid)
            configuracion = obtener_configuracion()

            claims = jwt.decode(
                token,
                key=clave,
                algorithms=["ES256"],
                audience=configuracion.jwt_audience,
                issuer=configuracion.jwt_issuer,
                options={
                    "require": [
                        "exp",
                        "iat",
                        "sub",
                        "iss",
                        "aud",
                        "role",
                    ],
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_iat": True,
                    "verify_iss": True,
                    "verify_aud": True,
                },
                leeway=30,
            )

            if claims.get("role") != "authenticated":
                raise HTTPException(
                    status_code=403,
                    detail="El token no pertenece a un usuario autenticado.",
                )

            UUID(claims["sub"])

            return claims

        except HTTPException:
            raise

        except (jwt.PyJWTError, ValueError, TypeError, KeyError) as error:
            raise HTTPException(
                status_code=401,
                detail="Token invalido, vencido o no autorizado.",
                headers={"WWW-Authenticate": "Bearer"},
            ) from error


verificador_jwt = VerificadorJWT()
