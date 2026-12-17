
"""Base declarativa compartida de SQLAlchemy."""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


CONVENCIONES_NOMBRES = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class BaseDatos(DeclarativeBase):
    """Clase base para los modelos persistentes."""

    metadata = MetaData(
        naming_convention=CONVENCIONES_NOMBRES
    )
