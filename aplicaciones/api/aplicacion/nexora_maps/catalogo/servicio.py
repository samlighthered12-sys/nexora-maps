"""Servicio del catálogo compartido de Nexora Maps y Mesa Libre."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select, text

from aplicacion.infraestructura import base_datos
from aplicacion.infraestructura.modelos import CategoriaDB

from aplicacion.nexora_maps.lugares.modelos import Lugar
from aplicacion.nexora_maps.lugares.esquemas import (
    LoteImportacionCrear,
    LoteImportacionRespuesta,
)
from aplicacion.nexora_maps.lugares.repositorio import (
    RepositorioLugares,
    repositorio_lugares,
)


CATEGORIAS = [
    {"id": "restaurantes", "nombre": "Restaurantes"},
    {"id": "cafeterias", "nombre": "Cafeterías"},
    {"id": "comida_rapida", "nombre": "Comida rápida"},
    {"id": "bares", "nombre": "Bares"},
    {"id": "hoteles", "nombre": "Hoteles"},
    {"id": "hospitales", "nombre": "Hospitales"},
    {"id": "clinicas", "nombre": "Clínicas"},
    {"id": "farmacias", "nombre": "Farmacias"},
    {"id": "escuelas", "nombre": "Escuelas"},
    {"id": "universidades", "nombre": "Universidades"},
    {"id": "parques", "nombre": "Parques"},
    {"id": "museos", "nombre": "Museos"},
    {"id": "centros_comerciales", "nombre": "Centros comerciales"},
    {"id": "gimnasios", "nombre": "Gimnasios"},
    {"id": "bancos", "nombre": "Bancos"},
    {"id": "gasolineras", "nombre": "Gasolineras"},
    {"id": "supermercados", "nombre": "Supermercados"},
    {"id": "servicios", "nombre": "Servicios"},
    {"id": "turismo", "nombre": "Turismo"},
    {"id": "transporte", "nombre": "Transporte"},
]


CODIGOS_POR_ID = {
    "restaurantes": "restaurant",
    "cafeterias": "cafe",
    "comida_rapida": "fast_food",
    "bares": "bar",
    "hoteles": "hotel",
    "hospitales": "hospital",
    "clinicas": "clinic",
    "farmacias": "pharmacy",
    "escuelas": "school",
    "universidades": "university",
    "parques": "park",
    "museos": "museum",
    "centros_comerciales": "mall",
    "gimnasios": "gym",
    "bancos": "bank",
    "gasolineras": "gas_station",
    "supermercados": "supermarket",
    "servicios": "services",
    "turismo": "tourism",
    "transporte": "transport",
}

IDS_POR_CODIGO = {
    codigo: identificador
    for identificador, codigo in CODIGOS_POR_ID.items()
}

NOMBRES_EN = {
    "restaurantes": "Restaurants",
    "cafeterias": "Cafes",
    "comida_rapida": "Fast food",
    "bares": "Bars",
    "hoteles": "Hotels",
    "hospitales": "Hospitals",
    "clinicas": "Clinics",
    "farmacias": "Pharmacies",
    "escuelas": "Schools",
    "universidades": "Universities",
    "parques": "Parks",
    "museos": "Museums",
    "centros_comerciales": "Shopping malls",
    "gimnasios": "Gyms",
    "bancos": "Banks",
    "gasolineras": "Gas stations",
    "supermercados": "Supermarkets",
    "servicios": "Services",
    "turismo": "Tourist attractions",
    "transporte": "Transport",
}


class ServicioCatalogo:

    def __init__(self, repositorio: RepositorioLugares):
        self.repositorio = repositorio

    async def listar_categorias(
        self,
        idioma: str = "es",
        aplicacion: str = "nexora_maps",
    ) -> list[dict]:

        if base_datos.motor is None:
            categorias = []

            for categoria in CATEGORIAS:
                identificador = categoria["id"]

                alcance = (
                    "both"
                    if identificador in {
                        "restaurantes",
                        "cafeterias",
                        "comida_rapida",
                        "bares",
                    }
                    else "nexora_maps"
                )

                if alcance not in (aplicacion, "both"):
                    continue

                nombre_es = categoria["nombre"]
                nombre_en = NOMBRES_EN[identificador]

                categorias.append({
                    "id": identificador,
                    "nombre": nombre_es if idioma == "es" else nombre_en,
                    "codigo": CODIGOS_POR_ID[identificador],
                    "nombre_es": nombre_es,
                    "nombre_en": nombre_en,
                    "app_scope": alcance,
                })

            return categorias

        consulta = (
            select(
                CategoriaDB.id,
                CategoriaDB.code,
                CategoriaDB.name_es,
                CategoriaDB.name_en,
                CategoriaDB.app_scope,
                CategoriaDB.sort_order,
            )
            .where(
                CategoriaDB.is_active.is_(True),
                CategoriaDB.app_scope.in_([aplicacion, "both"]),
            )
            .order_by(
                CategoriaDB.sort_order,
                CategoriaDB.name_es,
            )
        )

        async with base_datos.motor.connect() as conexion:
            async with conexion.begin():
                await conexion.execute(text("SET LOCAL ROLE anon"))
                resultado = await conexion.execute(consulta)
                registros = resultado.mappings().all()

        categorias = []

        for registro in registros:
            codigo = registro["code"]
            identificador = IDS_POR_CODIGO.get(codigo, codigo)

            nombre_es = registro["name_es"]
            nombre_en = registro["name_en"]

            categorias.append({
                "id": identificador,
                "nombre": nombre_es if idioma == "es" else nombre_en,
                "codigo": codigo,
                "nombre_es": nombre_es,
                "nombre_en": nombre_en,
                "uuid": str(registro["id"]),
                "app_scope": registro["app_scope"],
            })

        return categorias

    async def importar_lote(
        self,
        datos: LoteImportacionCrear,
    ) -> LoteImportacionRespuesta:

        categorias = {x["id"] for x in CATEGORIAS}

        if datos.categoria not in categorias:
            from aplicacion.compartido.excepciones import ErrorNegocio

            raise ErrorNegocio(
                "La categoría indicada no existe en el catálogo."
            )

        identificador_lote = uuid4()
        lugares = []

        for entrada in datos.lugares:
            valores = entrada.model_dump()
            identificador_externo = valores.pop(
                "identificador_externo"
            )

            lugar = Lugar(
                **valores,
                categoria=datos.categoria,
                fuente_datos=datos.fuente_datos,
                identificador_externo=identificador_externo,
                verificado=False,
                fecha_verificacion=None,
                lote_importacion=identificador_lote,
                estado_revision="pendiente",
            )

            lugares.append(lugar)

        guardados = await self.repositorio.crear_lote(lugares)

        return LoteImportacionRespuesta(
            identificador_lote=identificador_lote,
            categoria=datos.categoria,
            fuente_datos=datos.fuente_datos,
            cantidad=len(guardados),
            estado="pendiente_revision",
            fecha_importacion=datetime.now(timezone.utc),
            identificadores=[
                x.identificador for x in guardados
            ],
        )


servicio_catalogo = ServicioCatalogo(repositorio_lugares)
