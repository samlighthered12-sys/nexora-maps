"""Repositorio PostgreSQL/PostGIS para nexora_maps.places."""

from datetime import datetime, timezone
from uuid import UUID

from geoalchemy2.elements import WKTElement
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from aplicacion.compartido.excepciones import (
    RecursoDuplicado,
    RecursoNoEncontrado,
)
from aplicacion.infraestructura.modelos import CategoriaDB, LugarDB
from aplicacion.nexora_maps.lugares.modelos import Lugar


CODIGOS_CATEGORIA = {
    "restaurante": "restaurant",
    "restaurantes": "restaurant",
    "restaurant": "restaurant",
    "cafeteria": "cafe",
    "cafeterias": "cafe",
    "cafe": "cafe",
    "comida_rapida": "fast_food",
    "fast_food": "fast_food",
    "bar": "bar",
    "bares": "bar",
    "hotel": "hotel",
    "hoteles": "hotel",
    "hospital": "hospital",
    "hospitales": "hospital",
    "clinica": "clinic",
    "clinicas": "clinic",
    "farmacia": "pharmacy",
    "farmacias": "pharmacy",
    "escuela": "school",
    "escuelas": "school",
    "universidad": "university",
    "universidades": "university",
    "parque": "park",
    "parques": "park",
    "museo": "museum",
    "museos": "museum",
    "centro_comercial": "mall",
    "centros_comerciales": "mall",
    "gimnasio": "gym",
    "gimnasios": "gym",
    "banco": "bank",
    "bancos": "bank",
    "gasolinera": "gas_station",
    "gasolineras": "gas_station",
    "supermercado": "supermarket",
    "supermercados": "supermarket",
    "turismo": "tourism",
    "transporte": "transport",
    "servicio": "services",
    "servicios": "services",
}

SLUGS_CATEGORIA = {
    "restaurant": "restaurantes",
    "cafe": "cafeterias",
    "fast_food": "comida_rapida",
    "bar": "bares",
    "hotel": "hoteles",
    "hospital": "hospitales",
    "clinic": "clinicas",
    "pharmacy": "farmacias",
    "school": "escuelas",
    "university": "universidades",
    "park": "parques",
    "museum": "museos",
    "mall": "centros_comerciales",
    "gym": "gimnasios",
    "bank": "bancos",
    "gas_station": "gasolineras",
    "supermarket": "supermercados",
    "tourism": "turismo",
    "transport": "transporte",
    "services": "servicios",
}


class RepositorioLugaresPostgreSQL:
    """Operaciones persistentes; la sesión y su transacción son externas."""

    async def _categoria(
        self,
        sesion: AsyncSession,
        categoria: str,
    ) -> CategoriaDB:
        codigo = CODIGOS_CATEGORIA.get(categoria.casefold(), categoria.casefold())

        resultado = await sesion.execute(
            select(CategoriaDB).where(
                CategoriaDB.code == codigo,
                CategoriaDB.is_active.is_(True),
            )
        )
        registro = resultado.scalar_one_or_none()

        if registro is None:
            raise ValueError(f"Categoría no encontrada o inactiva: {categoria}")

        return registro

    def _convertir(
        self,
        registro: LugarDB,
        codigo_categoria: str | None,
    ) -> Lugar:
        return Lugar(
            nombre=registro.name,
            categoria=SLUGS_CATEGORIA.get(
                codigo_categoria or "",
                codigo_categoria or "sin_categoria",
            ),
            latitud=registro.latitude,
            longitud=registro.longitude,
            direccion=registro.address,
            ciudad=registro.city,
            estado=registro.state,
            pais=registro.country,
            descripcion=registro.description,
            telefono=registro.phone,
            sitio_web=registro.website_url,
            colonia=registro.neighborhood,
            codigo_postal=registro.postal_code,
            fuente_datos=registro.source_name,
            identificador_externo=registro.external_id,
            verificado=registro.verification_status == "verified",
            estado_revision=registro.review_status,
            activo=registro.is_active,
            identificador=registro.id,
            fecha_creacion=registro.created_at,
            fecha_actualizacion=registro.updated_at,
        )

    async def crear(
        self,
        sesion: AsyncSession,
        lugar: Lugar,
        propietario_id: UUID,
        es_demo: bool = False,
    ) -> Lugar:
        categoria = await self._categoria(sesion, lugar.categoria)

        registro = LugarDB(
            category_id=categoria.id,
            name=lugar.nombre,
            description=lugar.descripcion,
            address=lugar.direccion,
            neighborhood=lugar.colonia,
            postal_code=lugar.codigo_postal,
            city=lugar.ciudad,
            state=lugar.estado,
            country=lugar.pais,
            country_code="MX" if lugar.pais.casefold() == "mexico" else "MX",
            latitude=lugar.latitud,
            longitude=lugar.longitud,
            location=WKTElement(
                f"POINT({lugar.longitud} {lugar.latitud})",
                srid=4326,
            ),
            phone=lugar.telefono,
            website_url=lugar.sitio_web,
            source_name=lugar.fuente_datos,
            external_id=lugar.identificador_externo,
            owner_user_id=propietario_id,
            verification_status="pending",
            review_status="pending",
            is_active=True,
            is_demo=es_demo,
        )

        sesion.add(registro)

        try:
            await sesion.flush()
        except IntegrityError as error:
            raise RecursoDuplicado(
                "El lugar ya existe o incumple una restricción de integridad."
            ) from error

        return self._convertir(registro, categoria.code)

    async def obtener(
        self,
        sesion: AsyncSession,
        identificador: UUID,
    ) -> Lugar:
        consulta = (
            select(LugarDB, CategoriaDB.code)
            .outerjoin(
                CategoriaDB,
                LugarDB.category_id == CategoriaDB.id,
            )
            .where(LugarDB.id == identificador)
        )

        resultado = await sesion.execute(consulta)
        fila = resultado.one_or_none()

        if fila is None:
            raise RecursoNoEncontrado("Lugar no encontrado.")

        registro, codigo = fila
        return self._convertir(registro, codigo)

    async def listar(
        self,
        sesion: AsyncSession,
        pagina: int = 1,
        limite: int = 20,
        busqueda: str | None = None,
        categoria: str | None = None,
        ciudad: str | None = None,
        activos: bool | None = True,
    ) -> tuple[list[Lugar], int]:
        consulta = (
            select(LugarDB, CategoriaDB.code)
            .outerjoin(
                CategoriaDB,
                LugarDB.category_id == CategoriaDB.id,
            )
        )

        if activos is not None:
            consulta = consulta.where(LugarDB.is_active.is_(activos))

        if busqueda:
            patron = f"%{busqueda.strip()}%"
            consulta = consulta.where(
                or_(
                    LugarDB.name.ilike(patron),
                    LugarDB.description.ilike(patron),
                )
            )

        if categoria:
            codigo = CODIGOS_CATEGORIA.get(
                categoria.casefold(),
                categoria.casefold(),
            )
            consulta = consulta.where(CategoriaDB.code == codigo)

        if ciudad:
            consulta = consulta.where(LugarDB.city.ilike(ciudad.strip()))

        consulta_conteo = (
            select(LugarDB.id)
            .outerjoin(
                CategoriaDB,
                LugarDB.category_id == CategoriaDB.id,
            )
        )

        if activos is not None:
            consulta_conteo = consulta_conteo.where(
                LugarDB.is_active.is_(activos)
            )

        if busqueda:
            patron = f"%{busqueda.strip()}%"
            consulta_conteo = consulta_conteo.where(
                or_(
                    LugarDB.name.ilike(patron),
                    LugarDB.description.ilike(patron),
                )
            )

        if categoria:
            codigo = CODIGOS_CATEGORIA.get(
                categoria.casefold(),
                categoria.casefold(),
            )
            consulta_conteo = consulta_conteo.where(
                CategoriaDB.code == codigo
            )

        if ciudad:
            consulta_conteo = consulta_conteo.where(
                LugarDB.city.ilike(ciudad.strip())
            )

        conteo = await sesion.execute(consulta_conteo)
        total = len(conteo.all())

        consulta = (
            consulta
            .order_by(LugarDB.name.asc())
            .offset((pagina - 1) * limite)
            .limit(limite)
        )

        resultado = await sesion.execute(consulta)

        lugares = [
            self._convertir(registro, codigo)
            for registro, codigo in resultado.all()
        ]

        return lugares, total

    async def actualizar(
        self,
        sesion: AsyncSession,
        identificador: UUID,
        cambios: dict,
    ) -> Lugar:
        resultado = await sesion.execute(
            select(LugarDB).where(LugarDB.id == identificador)
        )
        registro = resultado.scalar_one_or_none()

        if registro is None:
            raise RecursoNoEncontrado("Lugar no encontrado.")

        equivalencias = {
            "nombre": "name",
            "descripcion": "description",
            "direccion": "address",
            "colonia": "neighborhood",
            "codigo_postal": "postal_code",
            "ciudad": "city",
            "estado": "state",
            "pais": "country",
            "telefono": "phone",
            "sitio_web": "website_url",
        }

        codigo_categoria = None

        for campo, valor in cambios.items():
            if campo == "categoria":
                categoria = await self._categoria(sesion, valor)
                registro.category_id = categoria.id
                codigo_categoria = categoria.code
            elif campo == "latitud":
                registro.latitude = valor
            elif campo == "longitud":
                registro.longitude = valor
            elif campo in equivalencias:
                setattr(registro, equivalencias[campo], valor)

        if "latitud" in cambios or "longitud" in cambios:
            registro.location = WKTElement(
                f"POINT({registro.longitude} {registro.latitude})",
                srid=4326,
            )

        await sesion.flush()

        resultado_categoria = await sesion.execute(
            select(CategoriaDB.code).where(
                CategoriaDB.id == registro.category_id
            )
        )
        codigo_categoria = resultado_categoria.scalar_one_or_none()

        return self._convertir(registro, codigo_categoria)

    async def cambiar_estado(
        self,
        sesion: AsyncSession,
        identificador: UUID,
        activo: bool,
    ) -> Lugar:
        return await self._cambiar_estado_real(
            sesion,
            identificador,
            activo,
        )

    async def _cambiar_estado_real(
        self,
        sesion: AsyncSession,
        identificador: UUID,
        activo: bool,
    ) -> Lugar:
        resultado = await sesion.execute(
            select(LugarDB).where(LugarDB.id == identificador)
        )
        registro = resultado.scalar_one_or_none()

        if registro is None:
            raise RecursoNoEncontrado("Lugar no encontrado.")

        registro.is_active = activo
        await sesion.flush()

        categoria = await sesion.execute(
            select(CategoriaDB.code).where(
                CategoriaDB.id == registro.category_id
            )
        )

        return self._convertir(
            registro,
            categoria.scalar_one_or_none(),
        )

    async def eliminar(
        self,
        sesion: AsyncSession,
        identificador: UUID,
    ) -> None:
        # La baja lógica se conserva. La política RLS decide si el
        # usuario puede actualizar el registro.
        await self.cambiar_estado(sesion, identificador, False)

    async def crear_lote(
        self,
        sesion: AsyncSession,
        lugares: list[Lugar],
        propietario_id: UUID,
        es_demo: bool = False,
    ) -> list[Lugar]:
        if not 1 <= len(lugares) <= 20:
            raise ValueError(
                "Cada lote debe contener entre 1 y 20 lugares."
            )

        resultados = []

        for lugar in lugares:
            resultados.append(
                await self.crear(
                    sesion,
                    lugar,
                    propietario_id,
                    es_demo,
                )
            )

        return resultados


repositorio_lugares_postgres = RepositorioLugaresPostgreSQL()
