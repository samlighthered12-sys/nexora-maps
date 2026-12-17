"""Modelo SQLAlchemy para el catálogo compartido de categorías."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column

from aplicacion.infraestructura.base import BaseDatos


class CategoriaDB(BaseDatos):
    """Representa shared.categories en Supabase."""

    __tablename__ = "categories"
    __table_args__ = {"schema": "shared"}

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
        server_default=text("extensions.gen_random_uuid()"),
    )

    code: Mapped[str] = mapped_column(
        String,
        nullable=False,
        unique=True,
    )

    name_es: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    name_en: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    icon: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
    )

    parent_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("shared.categories.id", ondelete="SET NULL"),
        nullable=True,
    )

    app_scope: Mapped[str] = mapped_column(
        String,
        nullable=False,
        server_default=text("'both'"),
    )

    sort_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )
