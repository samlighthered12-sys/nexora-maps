"""Configuración centralizada de registros."""

import logging

from aplicacion.nucleo.configuracion import obtener_configuracion


def configurar_registro() -> None:
    configuracion = obtener_configuracion()

    nivel = (
        logging.DEBUG
        if configuracion.entorno.lower() == "desarrollo"
        else logging.INFO
    )

    logging.basicConfig(
        level=nivel,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        force=True,
    )