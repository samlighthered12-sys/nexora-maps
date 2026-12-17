"""Rutas de comprobacion de identidad y RLS."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from aplicacion.seguridad.dependencias import (
    obtener_claims,
    obtener_sesion_rls,
)


enrutador = APIRouter(
    prefix="/seguridad",
    tags=["seguridad"],
)


@enrutador.get("/yo")
async def comprobar_identidad(
    claims: dict = Depends(obtener_claims),
    sesion: AsyncSession = Depends(obtener_sesion_rls),
):
    resultado = await sesion.execute(
        text(
            "SELECT "
            "current_user AS rol_bd, "
            "auth.uid() AS usuario_bd"
        )
    )

    fila = resultado.mappings().one()

    return {
        "autenticado": True,
        "usuario_id": claims["sub"],
        "rol_token": claims["role"],
        "rol_base_datos": fila["rol_bd"],
        "usuario_base_datos": (
            str(fila["usuario_bd"])
            if fila["usuario_bd"] is not None
            else None
        ),
        "rls_contexto": (
            fila["rol_bd"] == "authenticated"
            and str(fila["usuario_bd"]) == claims["sub"]
        ),
    }
