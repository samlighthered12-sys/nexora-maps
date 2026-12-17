"""Excepciones controladas para la lógica de negocio."""


class ErrorNegocio(Exception):
    """Error esperado dentro de una operación de negocio."""

    def __init__(
        self,
        mensaje: str,
        codigo: str = "error_negocio",
        estado_http: int = 400,
    ):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo
        self.estado_http = estado_http


class RecursoNoEncontrado(ErrorNegocio):
    def __init__(self, mensaje: str = "El recurso solicitado no existe."):
        super().__init__(mensaje, "recurso_no_encontrado", 404)


class RecursoDuplicado(ErrorNegocio):
    def __init__(self, mensaje: str = "El recurso ya existe."):
        super().__init__(mensaje, "recurso_duplicado", 409)


class OperacionNoPermitida(ErrorNegocio):
    def __init__(self, mensaje: str = "La operación no está permitida."):
        super().__init__(mensaje, "operacion_no_permitida", 403)


class ServicioNoDisponible(ErrorNegocio):
    def __init__(self, mensaje: str = "El servicio no está disponible."):
        super().__init__(mensaje, "servicio_no_disponible", 503)