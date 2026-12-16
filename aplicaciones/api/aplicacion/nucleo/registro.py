import logging


def configurar_registro() -> None:
    """Configura el registro básico de eventos del backend."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )