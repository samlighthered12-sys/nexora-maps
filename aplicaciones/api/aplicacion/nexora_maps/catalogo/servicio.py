from datetime import datetime, timezone
from uuid import uuid4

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


class ServicioCatalogo:
    def __init__(self, repositorio: RepositorioLugares):
        self.repositorio = repositorio

    def listar_categorias(self):
        return CATEGORIAS

    async def importar_lote(
        self, datos: LoteImportacionCrear
    ) -> LoteImportacionRespuesta:
        categorias = {x["id"] for x in CATEGORIAS}
        if datos.categoria not in categorias:
            from aplicacion.compartido.excepciones import ErrorNegocio
            raise ErrorNegocio("La categoría indicada no existe en el catálogo.")

        identificador_lote = uuid4()
        lugares = []

        for entrada in datos.lugares:
            valores = entrada.model_dump()
            identificador_externo = valores.pop("identificador_externo")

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
            identificadores=[x.identificador for x in guardados],
        )


servicio_catalogo = ServicioCatalogo(repositorio_lugares)
