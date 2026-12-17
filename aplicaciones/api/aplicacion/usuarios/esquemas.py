"""Esquemas de entrada y salida para usuarios."""

import re
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UsuarioBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=2, max_length=60)
    apellido: str = Field(min_length=2, max_length=80)
    correo: str = Field(min_length=5, max_length=254)
    nombre_usuario: str = Field(min_length=3, max_length=30)
    biografia: str | None = Field(default=None, max_length=300)
    avatar_url: str | None = Field(default=None, max_length=1000)

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor: str) -> str:
        valor = valor.lower()
        patron = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(patron, valor):
            raise ValueError("El correo electrónico no es válido.")

        return valor

    @field_validator("nombre_usuario")
    @classmethod
    def validar_nombre_usuario(cls, valor: str) -> str:
        valor = valor.lower()

        if not re.fullmatch(r"^[a-z0-9_]{3,30}$", valor):
            raise ValueError(
                "El nombre de usuario solo admite letras, números y guion bajo."
            )

        return valor

    @field_validator("avatar_url")
    @classmethod
    def validar_avatar(cls, valor: str | None) -> str | None:
        if valor is not None and not valor.startswith(("https://", "http://")):
            raise ValueError("La dirección del avatar debe ser una URL HTTP o HTTPS.")
        return valor


class UsuarioCrear(UsuarioBase):
    """Datos necesarios para registrar un perfil."""


class UsuarioActualizar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str | None = Field(default=None, min_length=2, max_length=60)
    apellido: str | None = Field(default=None, min_length=2, max_length=80)
    nombre_usuario: str | None = Field(default=None, min_length=3, max_length=30)
    biografia: str | None = Field(default=None, max_length=300)
    avatar_url: str | None = Field(default=None, max_length=1000)

    @field_validator("nombre_usuario")
    @classmethod
    def validar_nombre_usuario(cls, valor: str | None) -> str | None:
        if valor is None:
            return valor

        valor = valor.lower()

        if not re.fullmatch(r"^[a-z0-9_]{3,30}$", valor):
            raise ValueError("Nombre de usuario no válido.")

        return valor

    @field_validator("avatar_url")
    @classmethod
    def validar_avatar(cls, valor: str | None) -> str | None:
        if valor is not None and not valor.startswith(("https://", "http://")):
            raise ValueError("La dirección del avatar debe ser una URL HTTP o HTTPS.")
        return valor


class UsuarioRespuesta(BaseModel):
    id: UUID
    nombre: str
    apellido: str
    correo: str
    nombre_usuario: str
    biografia: str | None
    avatar_url: str | None
    activo: bool
    creado_en: datetime
    actualizado_en: datetime


class UsuarioEstado(BaseModel):
    activo: bool